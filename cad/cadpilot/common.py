"""Shared schema constructors, strict validators, and Fusion 360 cm-unit helpers for Noah CadPilot recipes."""

from __future__ import annotations

import ast
import re
from typing import Any

ALLOWED_ZONES = {
    "sketch_create",
    "sketch_rect",
    "sketch_circle",
    "sketch_line",
    "sketch_dim",
    "sketch_finish",
    "solid_extrude",
    "solid_fillet",
    "solid_chamfer",
    "solid_shell",
    "solid_hole",
    "construct_plane",
    "sketch_pattern",
    "solid_pattern",
    "modify_move",
    "assemble_joint",
    "assemble_motion",
    "custom",
}

ALLOWED_SPATIAL_KINDS = {
    "origin",
    "xy_plane",
    "xz_plane",
    "yz_plane",
    "active_profile",
    "latest_body_top",
    "latest_body_center",
    "point3d",
}

ALLOWED_VERIFY_KINDS = {
    "in_sketch",
    "sketch_profile",
    "sketch_finished",
    "active_command",
    "body_count",
    "timeline_feature",
    "body_volume_decreased",
    "manual_or_timeline",
}

LEGACY_V23_PATTERNS = (
    "±139",
    "Ø85×68",
    "85 × 68",
    "+60, 0, +52",
)

FUSION_GHOST_HDR = """import adsk.core, adsk.fusion

def _ghost_init(root):
    cgs = root.customGraphicsGroups
    for i in range(cgs.count - 1, -1, -1):
        if cgs.item(i).id == '__CADPILOT_GHOST__':
            cgs.item(i).deleteMe()
    cg = cgs.add()
    cg.id = '__CADPILOT_GHOST__'
    return cg, adsk.fusion.TemporaryBRepManager.get()

def _box(tb, cx, cy, z0, z1, w, d):
    return tb.createBox(
        adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(cx, cy, (z0 + z1) * 0.5),
            adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0),
            w, d, abs(z1 - z0),
        )
    )

def _cyl_z(tb, cx, cy, z0, z1, r):
    return tb.createCylinderOrCone(
        adsk.core.Point3D.create(cx, cy, z0), r,
        adsk.core.Point3D.create(cx, cy, z1), r,
    )

def _cyl_x(tb, x0, x1, cy, cz, r):
    return tb.createCylinderOrCone(
        adsk.core.Point3D.create(x0, cy, cz), r,
        adsk.core.Point3D.create(x1, cy, cz), r,
    )

def _cyl_y(tb, cx, y0, y1, cz, r):
    return tb.createCylinderOrCone(
        adsk.core.Point3D.create(cx, y0, cz), r,
        adsk.core.Point3D.create(cx, y1, cz), r,
    )

def _add_ghost(cg, body, rgba=(105, 165, 225, 42)):
    c = adsk.core.Color.create(*rgba)
    ent = cg.addBRepBody(body)
    ent.color = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c, c, c, c, 0.2, 0.22)
    ent.isSelectable = False
    return ent
"""

FUSION_SHOWME_HDR = """import adsk.core, adsk.fusion, math

def _init():
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    try:
        design.designIntent = adsk.fusion.DesignIntentTypes.HybridDesignIntentType
    except Exception:
        pass
    return app, design, design.rootComponent

def _find_body(root, prefix):
    for i in range(root.bRepBodies.count):
        b = root.bRepBodies.item(i)
        if b.name.startswith(prefix):
            return b
    return root.bRepBodies.item(0) if root.bRepBodies.count > 0 else None

def _ring_profile(sk):
    return max(sk.profiles, key=lambda p: p.boundingBox.maxPoint.x - p.boundingBox.minPoint.x)

def _offset_plane(root, z_cm):
    pi = root.constructionPlanes.createInput()
    pi.setByOffset(root.xYConstructionPlane, adsk.core.ValueInput.createByReal(z_cm))
    return root.constructionPlanes.add(pi)

def _offset_xz(root, y_cm):
    pi = root.constructionPlanes.createInput()
    pi.setByOffset(root.xZConstructionPlane, adsk.core.ValueInput.createByReal(y_cm))
    return root.constructionPlanes.add(pi)

def _offset_yz(root, x_cm):
    pi = root.constructionPlanes.createInput()
    pi.setByOffset(root.yZConstructionPlane, adsk.core.ValueInput.createByReal(x_cm))
    return root.constructionPlanes.add(pi)

def _box_body(root, cx, cy, z_cm, w_cm, d_cm, h_cm, name=None, op=adsk.fusion.FeatureOperations.NewBodyFeatureOperation, body=None):
    pl = _offset_plane(root, z_cm) if abs(z_cm) > 1e-6 else root.xYConstructionPlane
    sk = root.sketches.add(pl)
    sk.sketchCurves.sketchLines.addCenterPointRectangle(
        adsk.core.Point3D.create(cx, cy, 0),
        adsk.core.Point3D.create(cx + w_cm * 0.5, cy + d_cm * 0.5, 0),
    )
    ei = root.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(h_cm))
    if body is not None and op != adsk.fusion.FeatureOperations.NewBodyFeatureOperation:
        ei.participantBodies = [body]
    ext = root.features.extrudeFeatures.add(ei)
    if name and ext.bodies.count > 0:
        ext.bodies.item(0).name = name
    return ext.bodies.item(0) if ext.bodies.count > 0 else body

def _cyl_body(root, cx, cy, z_cm, r_cm, h_cm, name=None, op=adsk.fusion.FeatureOperations.NewBodyFeatureOperation, body=None):
    pl = _offset_plane(root, z_cm) if abs(z_cm) > 1e-6 else root.xYConstructionPlane
    sk = root.sketches.add(pl)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cx, cy, 0), r_cm)
    ei = root.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(h_cm))
    if body is not None and op != adsk.fusion.FeatureOperations.NewBodyFeatureOperation:
        ei.participantBodies = [body]
    ext = root.features.extrudeFeatures.add(ei)
    if name and ext.bodies.count > 0:
        ext.bodies.item(0).name = name
    return ext.bodies.item(0) if ext.bodies.count > 0 else body

def _cut_circles(root, body, z_cm, centers_radii, depth_cm):
    pl = _offset_plane(root, z_cm) if abs(z_cm) > 1e-6 else root.xYConstructionPlane
    sk = root.sketches.add(pl)
    for cx, cy, r in centers_radii:
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cx, cy, 0), r)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(depth_cm))
    if body is not None:
        ei.participantBodies = [body]
    root.features.extrudeFeatures.add(ei)
"""


def _norm_params(params: list[Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for item in params:
        if isinstance(item, dict):
            entry: dict[str, Any] = {
                "label": str(item["label"]),
                "value": str(item["value"]),
            }
            if item.get("emphasis"):
                entry["emphasis"] = str(item["emphasis"])
            out.append(entry)
        elif isinstance(item, (tuple, list)):
            if len(item) >= 3 and item[2]:
                out.append({"label": str(item[0]), "value": str(item[1]), "emphasis": str(item[2])})
            else:
                out.append({"label": str(item[0]), "value": str(item[1])})
    return out


def make_op(
    title: str,
    tool: str,
    tool_path: str = "",
    plane_or_face: str = "origin",
    params: list[Any] | None = None,
    *,
    menu_path: str | None = None,
    shortcut: str | None = None,
    selection_note: str | None = None,
    operation_mode: str | None = None,
    hardware_ref: str | None = None,
    caution: str | None = None,
    zone: str = "solid_extrude",
    zone_label: str | None = None,
    spatial_kind: str = "origin",
    spatial_label: str | None = None,
    spatial_sublabel: str | None = None,
    point3d_mm: list[float] | tuple[float, float, float] | None = None,
) -> dict[str, Any]:
    """Build a StepOperation dict matching CadLearning types.ts."""
    op: dict[str, Any] = {
        "title": title,
        "tool": tool,
        "toolPath": tool_path or menu_path or tool,
        "planeOrFace": plane_or_face,
        "params": _norm_params(params or []),
    }
    if shortcut:
        op["shortcut"] = shortcut
    if selection_note:
        op["selectionNote"] = selection_note
    if operation_mode:
        op["operationMode"] = operation_mode
    if hardware_ref:
        op["hardwareRef"] = hardware_ref
    if caution:
        op["caution"] = caution
    if zone:
        op["toolbarHint"] = {
            "zone": zone if zone in ALLOWED_ZONES else "custom",
            "label": zone_label or title,
        }
    st: dict[str, Any] = {
        "kind": spatial_kind if spatial_kind in ALLOWED_SPATIAL_KINDS else "origin",
        "label": spatial_label or title,
    }
    if spatial_sublabel:
        st["sublabel"] = spatial_sublabel
    if point3d_mm is not None:
        st["point3dMm"] = [float(x) for x in point3d_mm]
        if st["kind"] == "origin":
            st["kind"] = "point3d"
    op["spatialTarget"] = st
    return op


def make_step(
    step_id: str,
    title: str,
    concept_why: str,
    action_korean: str,
    menu_path: str,
    english_term: str,
    verify: dict[str, Any],
    *,
    shortcut: str | None = None,
    target_values: list[Any] | None = None,
    checklist: list[str] | None = None,
    zone: str = "solid_extrude",
    zone_label: str | None = None,
    spatial_kind: str = "origin",
    spatial_label: str | None = None,
    spatial_sublabel: str | None = None,
    point3d_mm: list[float] | tuple[float, float, float] | None = None,
    operations: list[dict[str, Any]] | None = None,
    show_me_script: str | None = None,
    tips: list[str] | None = None,
    visibility_prep: dict[str, Any] | None = None,
    verify_check_note: str | None = None,
) -> dict[str, Any]:
    """Build a CadStep dict; index and operation order are finalized by make_recipe."""
    tv_list: list[dict[str, str]] = []
    for tv in target_values or []:
        if isinstance(tv, dict):
            tv_list.append({"label": str(tv["label"]), "value": str(tv["value"])})
        else:
            tv_list.append({"label": str(tv[0]), "value": str(tv[1])})

    cl_list: list[dict[str, str]] = []
    for k, label in enumerate(checklist or [title]):
        if isinstance(label, dict):
            cl_list.append({"id": str(label.get("id", f"c{k+1}")), "label": str(label["label"])})
        else:
            cl_list.append({"id": f"c{k+1}", "label": str(label)})

    st: dict[str, Any] = {
        "kind": spatial_kind if spatial_kind in ALLOWED_SPATIAL_KINDS else "origin",
        "label": spatial_label or title,
    }
    if spatial_sublabel:
        st["sublabel"] = spatial_sublabel
    if point3d_mm is not None:
        st["point3dMm"] = [float(x) for x in point3d_mm]
        if st["kind"] == "origin":
            st["kind"] = "point3d"

    step: dict[str, Any] = {
        "id": step_id,
        "index": 0,
        "title": title,
        "conceptWhy": concept_why,
        "actionKorean": action_korean,
        "menuPath": menu_path,
        "englishTerm": english_term,
        "targetValues": tv_list,
        "checklist": cl_list,
        "spatialTarget": st,
        "toolbarHint": {
            "zone": zone if zone in ALLOWED_ZONES else "custom",
            "label": zone_label or menu_path,
        },
        "verify": verify,
        "operations": operations or [],
    }
    if shortcut:
        step["shortcut"] = shortcut
    if show_me_script:
        step["showMeScript"] = show_me_script
    if tips:
        step["tips"] = list(tips)
    if visibility_prep:
        step["visibilityPrep"] = dict(visibility_prep)
    if verify_check_note:
        step["verifyCheckNote"] = verify_check_note
    return step


def make_recipe(
    recipe_id: str,
    title: str,
    subtitle: str,
    difficulty: str,
    estimated_minutes: int,
    target_dims_mm: tuple[float, float, float] | list[float] | dict[str, float],
    summary: str,
    hardware_specs: list[dict[str, Any]],
    ghost_script: str,
    steps: list[dict[str, Any]],
    created_at: int,
) -> dict[str, Any]:
    """Build a complete PartRecipe dict with normalized indices and operation orders."""
    if isinstance(target_dims_mm, dict):
        dims = {
            "width": float(target_dims_mm["width"]),
            "depth": float(target_dims_mm["depth"]),
            "height": float(target_dims_mm["height"]),
        }
    else:
        dims = {
            "width": float(target_dims_mm[0]),
            "depth": float(target_dims_mm[1]),
            "height": float(target_dims_mm[2]),
        }

    norm_steps: list[dict[str, Any]] = []
    for idx, raw in enumerate(steps):
        st = dict(raw)
        st["index"] = idx
        norm_ops: list[dict[str, Any]] = []
        for op_idx, op in enumerate(st.get("operations", [])):
            op_copy = dict(op)
            op_copy["id"] = f"op-{idx + 1}-{op_idx + 1}"
            op_copy["order"] = op_idx
            norm_ops.append(op_copy)
        st["operations"] = norm_ops
        norm_steps.append(st)

    return {
        "id": recipe_id,
        "title": title,
        "subtitle": subtitle,
        "difficulty": difficulty if difficulty in ("beginner", "intermediate") else "beginner",
        "buildMode": "production",
        "estimatedMinutes": int(estimated_minutes),
        "source": "antigravity",
        "targetDimensionsMm": dims,
        "summary": summary,
        "units": "mm",
        "hardwareSpecs": hardware_specs,
        "ghostScript": ghost_script,
        "steps": norm_steps,
        "createdAt": int(created_at),
    }


def _check_fusion_python(code: str, label: str, errors: list[str]) -> None:
    if not code or "def run(" not in code:
        errors.append(f"{label}: missing 'def run(' entrypoint")
        return
    try:
        ast.parse(code)
    except SyntaxError as exc:
        errors.append(f"{label}: SyntaxError at line {exc.lineno}: {exc.msg}")


def _check_spatial_target(st: dict[str, Any], label: str, errors: list[str]) -> None:
    kind = st.get("kind")
    if kind not in ALLOWED_SPATIAL_KINDS:
        errors.append(f"{label}: invalid spatialTarget.kind '{kind}'")
        return
    if kind == "point3d":
        pt = st.get("point3dMm")
        if not isinstance(pt, list) or len(pt) != 3 or not all(isinstance(v, (int, float)) for v in pt):
            errors.append(f"{label}: spatialTarget.kind='point3d' requires 3-number point3dMm")


def _check_text_guardrails(text: str, label: str, errors: list[str]) -> None:
    for legacy in LEGACY_V23_PATTERNS:
        if legacy in text:
            errors.append(f"{label}: contains legacy v2.3 pattern '{legacy}'")
    if "양면" in text and re.search(r"양면[^.\n]*-\d", text):
        errors.append(f"{label}: '양면' Two-Sides extrude must not specify negative distance")


def validate_recipe(recipe: dict[str, Any], expected_steps: int = 8) -> None:
    """Strictly validate a PartRecipe against CadLearning types.ts, HUD rules, and NOMAD v2.4.0 ICD."""
    errors: list[str] = []
    required_top = [
        "id",
        "title",
        "subtitle",
        "difficulty",
        "buildMode",
        "estimatedMinutes",
        "source",
        "targetDimensionsMm",
        "summary",
        "units",
        "hardwareSpecs",
        "ghostScript",
        "steps",
        "createdAt",
    ]
    for key in required_top:
        if key not in recipe or recipe[key] is None:
            errors.append(f"top-level missing '{key}'")

    if recipe.get("buildMode") != "production":
        errors.append(f"{recipe.get('id')}: buildMode must be 'production'")
    if recipe.get("units") != "mm":
        errors.append(f"{recipe.get('id')}: units must be 'mm'")
    if not recipe.get("hardwareSpecs"):
        errors.append(f"{recipe.get('id')}: hardwareSpecs must be non-empty")

    ghost = recipe.get("ghostScript") or ""
    _check_fusion_python(ghost, f"{recipe.get('id')}.ghostScript", errors)
    if "__CADPILOT_GHOST__" not in ghost:
        errors.append(f"{recipe.get('id')}.ghostScript: missing '__CADPILOT_GHOST__' group id")
    if "addNewComponent" in ghost:
        errors.append(f"{recipe.get('id')}.ghostScript: must NOT call addNewComponent")

    steps = recipe.get("steps", [])
    if len(steps) != expected_steps:
        errors.append(f"{recipe.get('id')}: expected {expected_steps} steps, got {len(steps)}")

    for i, step in enumerate(steps):
        sid = step.get("id", f"step-{i}")
        ak = step.get("actionKorean", "")
        if not ak or len(ak) > 55:
            errors.append(f"{sid}: actionKorean length {len(ak)} invalid (must be 1..55): '{ak}'")
        if step.get("index") != i:
            errors.append(f"{sid}: index={step.get('index')} != {i}")
        if not step.get("checklist"):
            errors.append(f"{sid}: empty checklist")
        if not step.get("targetValues"):
            errors.append(f"{sid}: empty targetValues")
        if not step.get("operations"):
            errors.append(f"{sid}: empty operations[]")

        th = step.get("toolbarHint") or {}
        if th.get("zone") not in ALLOWED_ZONES:
            errors.append(f"{sid}: invalid toolbarHint.zone '{th.get('zone')}'")

        st = step.get("spatialTarget") or {}
        _check_spatial_target(st, sid, errors)

        vf = step.get("verify") or {}
        if vf.get("kind") not in ALLOWED_VERIFY_KINDS:
            errors.append(f"{sid}: invalid verify.kind '{vf.get('kind')}'")

        _check_text_guardrails(ak, f"{sid}.actionKorean", errors)
        _check_text_guardrails(step.get("conceptWhy", ""), f"{sid}.conceptWhy", errors)
        for tip in step.get("tips", []):
            _check_text_guardrails(tip, f"{sid}.tips", errors)

        for k, op in enumerate(step.get("operations", [])):
            if op.get("order") != k or not isinstance(op.get("order"), int):
                errors.append(f"{sid} op[{k}]: invalid order={op.get('order')}")
            oth = op.get("toolbarHint") or {}
            if oth and oth.get("zone") not in ALLOWED_ZONES:
                errors.append(f"{sid} op[{k}]: invalid toolbarHint.zone '{oth.get('zone')}'")
            ost = op.get("spatialTarget") or {}
            if ost:
                _check_spatial_target(ost, f"{sid} op[{k}]", errors)
            for p in op.get("params", []):
                _check_text_guardrails(f"{p.get('label', '')} {p.get('value', '')}", f"{sid} op[{k}].params", errors)

        if step.get("showMeScript"):
            _check_fusion_python(step["showMeScript"], f"{sid}.showMeScript", errors)
        else:
            errors.append(f"{sid}: missing showMeScript")

    if errors:
        raise ValueError("Recipe validation failed:\n  - " + "\n  - ".join(errors))
