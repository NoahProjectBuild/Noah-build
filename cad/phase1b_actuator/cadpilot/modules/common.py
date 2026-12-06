"""Shared schema constructors and strict validators for Noah Phase 1B CadPilot recipes."""

from __future__ import annotations

import ast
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


def validate_recipe(recipe: dict[str, Any]) -> None:
    """Strictly validate a PartRecipe against CadLearning types.ts & HUD rules."""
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

    if recipe.get("ghostScript"):
        _check_fusion_python(recipe["ghostScript"], f"{recipe.get('id')}.ghostScript", errors)

    steps = recipe.get("steps", [])
    if len(steps) != 8:
        errors.append(f"{recipe.get('id')}: expected 8 steps, got {len(steps)}")

    for i, step in enumerate(steps):
        sid = step.get("id", f"step-{i}")
        ak = step.get("actionKorean", "")
        if not ak or len(ak) > 55:
            errors.append(f"{sid}: actionKorean length {len(ak)} > 55 ('{ak}')")
        if step.get("index") != i:
            errors.append(f"{sid}: index={step.get('index')} != {i}")
        if not step.get("checklist"):
            errors.append(f"{sid}: empty checklist")
        if not step.get("targetValues"):
            errors.append(f"{sid}: empty targetValues")

        th = step.get("toolbarHint") or {}
        if th.get("zone") not in ALLOWED_ZONES:
            errors.append(f"{sid}: invalid toolbarHint.zone '{th.get('zone')}'")

        st = step.get("spatialTarget") or {}
        if st.get("kind") not in ALLOWED_SPATIAL_KINDS:
            errors.append(f"{sid}: invalid spatialTarget.kind '{st.get('kind')}'")

        vf = step.get("verify") or {}
        if vf.get("kind") not in ALLOWED_VERIFY_KINDS:
            errors.append(f"{sid}: invalid verify.kind '{vf.get('kind')}'")

        for k, op in enumerate(step.get("operations", [])):
            if op.get("order") != k or not isinstance(op.get("order"), int):
                errors.append(f"{sid} op[{k}]: invalid order={op.get('order')}")
            oth = op.get("toolbarHint") or {}
            if oth and oth.get("zone") not in ALLOWED_ZONES:
                errors.append(f"{sid} op[{k}]: invalid toolbarHint.zone '{oth.get('zone')}'")
            ost = op.get("spatialTarget") or {}
            if ost and ost.get("kind") not in ALLOWED_SPATIAL_KINDS:
                errors.append(f"{sid} op[{k}]: invalid spatialTarget.kind '{ost.get('kind')}'")

        if step.get("showMeScript"):
            _check_fusion_python(step["showMeScript"], f"{sid}.showMeScript", errors)

    if errors:
        raise ValueError("Recipe validation failed:\n  - " + "\n  - ".join(errors))
