"""Noah Phase 1B 7.0:1 전위 헤링본(Double-Helical) 유성기어 생성 & ISO 21771 검증 스크립트.

이 스크립트는 두 가지 환경에서 모두 동작하도록 설계되었습니다:
1. Fusion 360 내부 (Scripts & Add-Ins -> Run):
   `run(context)` 진입점을 통해 `Noah_1B_Herringbone_7to1` 컴포넌트를 생성하고,
   `Sun_12T`, `Planet_30T_1`, `Ring_72T_Lower` / `Ring_72T_Upper` (Z=+46.0 mm 분할)
   솔리드 바디를 모델링합니다. (모든 길이 mm -> cm, 각도 deg -> rad 변환 준수)
2. 독립 Python 3 CLI (`python generate_noah_herringbone_gears.py --verify`):
   외부 라이브러리 의존성 없이 ISO 21771 기어 제원표, 중심거리, 인접 유성 간섭 여유,
   스테이터 볼트원(PCD Ø76.0 mm) 살두께, 헬릭스 방향 규칙을 출력하고 assert 검증합니다.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from typing import List, Tuple

# ---------------------------------------------------------------------------
# Single Source of Truth (contracts/system_params.yaml v2.3 & icd_mechanical.md)
# ---------------------------------------------------------------------------
MT_MM: float = 0.90
ALPHA_N_DEG: float = 20.0
BETA_DEG: float = 22.0
HALF_FACE_WIDTH_MM: float = 5.0
TOTAL_FACE_WIDTH_MM: float = 10.0

Z_SUN: int = 12
Z_PLANET: int = 30
Z_RING: int = 72
NUM_PLANETS: int = 3

XN_SUN: float = 0.28
XN_PLANET: float = 0.00
XN_RING: float = 0.28

DEFAULT_RADIAL_CLEARANCE_MM: float = 0.06  # 3D 프린팅(PA6-CF/PETG-CF) 내치 반경 클리어런스

# Z-Axis Stackup Coordinates (mm, Z=0.0 at rear cover mounting datum — Act-B 50mm)
Z_MESH_START_MM: float = 32.5
Z_APEX_SPLIT_MM: float = 37.5
Z_MESH_END_MM: float = 42.5
Z_RING_HOUSING_START_MM: float = 30.5
Z_RING_HOUSING_END_MM: float = 42.5

RING_OUTER_DIAMETER_MM: float = 85.0
STATOR_BOLT_PCD_MM: float = 76.0
STATOR_BOLT_HOLE_MM: float = 3.4
SUN_BORE_DIAMETER_MM: float = 5.15
PLANET_BORE_DIAMETER_MM: float = 10.15


@dataclass(frozen=True)
class GearSpec:
    name: str
    teeth: int
    x_n: float
    x_t: float
    is_internal: bool
    d_mm: float
    db_mm: float
    da_mm: float
    df_mm: float
    twist_5mm_deg: float


@dataclass(frozen=True)
class PlanetarySummary:
    mn_mm: float
    alpha_t_deg: float
    alpha_wt_deg: float
    a_std_mm: float
    a_work_mm: float
    carrier_pcd_mm: float
    ratio: float
    assembly_quotient: float
    planet_center_dist_mm: float
    planet_tip_clearance_mm: float
    ring_root_radius_mm: float
    ring_root_radius_with_clear_mm: float
    stator_bolt_inner_radius_mm: float
    stator_wall_thickness_mm: float
    stator_wall_with_clear_mm: float
    sun: GearSpec
    planet: GearSpec
    ring: GearSpec


def involute(angle_rad: float) -> float:
    return math.tan(angle_rad) - angle_rad


def solve_inv(target_inv: float, init_rad: float) -> float:
    alpha = init_rad
    for _ in range(40):
        err = involute(alpha) - target_inv
        if abs(err) < 1e-13:
            break
        deriv = math.tan(alpha) ** 2
        alpha -= err / deriv
    return alpha


def compute_planetary_summary() -> PlanetarySummary:
    alpha_n = math.radians(ALPHA_N_DEG)
    beta = math.radians(BETA_DEG)

    mn = MT_MM * math.cos(beta)
    alpha_t = math.atan(math.tan(alpha_n) / math.cos(beta))

    inv_at = involute(alpha_t)
    inv_awt = inv_at + 2.0 * (XN_SUN + XN_PLANET) * math.tan(alpha_n) / (Z_SUN + Z_PLANET)
    awt = solve_inv(inv_awt, alpha_t)

    a_std = MT_MM * (Z_SUN + Z_PLANET) / 2.0
    a_work = a_std * math.cos(alpha_t) / math.cos(awt)

    #Verify coaxiality with Planet-Ring pair
    inv_awt_pr = inv_at + 2.0 * (XN_RING - XN_PLANET) * math.tan(alpha_n) / (Z_RING - Z_PLANET)
    awt_pr = solve_inv(inv_awt_pr, alpha_t)
    a_work_pr = (MT_MM * (Z_RING - Z_PLANET) / 2.0) * math.cos(alpha_t) / math.cos(awt_pr)
    if abs(a_work - a_work_pr) > 1e-9:
        raise ValueError(f"Non-coaxial center distances: S-P={a_work:.6f}, P-R={a_work_pr:.6f}")

    def build_spec(name: str, z: int, x_n: float, is_internal: bool, hand_sign: float) -> GearSpec:
        d = MT_MM * z
        db = d * math.cos(alpha_t)
        x_t = x_n / math.cos(beta)
        if not is_internal:
            da = d + 2.0 * mn * (1.0 + x_n)
            df = d - 2.0 * mn * (1.25 - x_n)
        else:
            da = d - 2.0 * mn * (1.0 - x_n)
            df = d + 2.0 * mn * (1.25 + x_n)
        twist_deg = hand_sign * math.degrees(2.0 * HALF_FACE_WIDTH_MM * math.tan(beta) / d)
        return GearSpec(
            name=name,
            teeth=z,
            x_n=x_n,
            x_t=x_t,
            is_internal=is_internal,
            d_mm=d,
            db_mm=db,
            da_mm=da,
            df_mm=df,
            twist_5mm_deg=twist_deg,
        )

    # Helix Hand Rule:
    # - Sun (+1) & Planet (-1): opposite hand for external mesh
    # - Planet (-1) & Ring (-1): SAME hand for internal mesh
    sun = build_spec("Sun_12T", Z_SUN, XN_SUN, False, +1.0)
    planet = build_spec("Planet_30T", Z_PLANET, XN_PLANET, False, -1.0)
    ring = build_spec("Ring_72T", Z_RING, XN_RING, True, -1.0)

    planet_center_dist = math.sqrt(3.0) * a_work
    planet_tip_clearance = planet_center_dist - planet.da_mm

    ring_root_r = ring.df_mm / 2.0
    ring_root_r_clear = ring_root_r + DEFAULT_RADIAL_CLEARANCE_MM
    bolt_inner_r = (STATOR_BOLT_PCD_MM - STATOR_BOLT_HOLE_MM) / 2.0

    return PlanetarySummary(
        mn_mm=mn,
        alpha_t_deg=math.degrees(alpha_t),
        alpha_wt_deg=math.degrees(awt),
        a_std_mm=a_std,
        a_work_mm=a_work,
        carrier_pcd_mm=2.0 * a_work,
        ratio=1.0 + Z_RING / Z_SUN,
        assembly_quotient=(Z_SUN + Z_RING) / NUM_PLANETS,
        planet_center_dist_mm=planet_center_dist,
        planet_tip_clearance_mm=planet_tip_clearance,
        ring_root_radius_mm=ring_root_r,
        ring_root_radius_with_clear_mm=ring_root_r_clear,
        stator_bolt_inner_radius_mm=bolt_inner_r,
        stator_wall_thickness_mm=bolt_inner_r - ring_root_r,
        stator_wall_with_clear_mm=bolt_inner_r - ring_root_r_clear,
        sun=sun,
        planet=planet,
        ring=ring,
    )


def verify_summary(summary: PlanetarySummary) -> None:
    assert abs(summary.ratio - 7.0) < 1e-9, "Gear ratio must be 7.0"
    assert abs(summary.assembly_quotient - round(summary.assembly_quotient)) < 1e-9, "Assembly condition failed"
    assert abs(summary.mn_mm - 0.834465) < 1e-4, f"Unexpected mn: {summary.mn_mm}"
    assert abs(summary.alpha_t_deg - 21.4327) < 1e-3, f"Unexpected alpha_t: {summary.alpha_t_deg}"
    assert abs(summary.alpha_wt_deg - 23.0908) < 1e-2, f"Unexpected alpha_wt: {summary.alpha_wt_deg}"
    assert abs(summary.a_work_mm - 19.1252) < 0.01, f"Unexpected working center distance: {summary.a_work_mm}"
    assert summary.planet_tip_clearance_mm > 4.0, f"Planet tip clearance too small: {summary.planet_tip_clearance_mm}"
    assert summary.stator_wall_with_clear_mm > 2.5, f"Stator bolt wall too thin: {summary.stator_wall_with_clear_mm}"
    # Verify Helix Hand Rule
    assert summary.sun.twist_5mm_deg * summary.planet.twist_5mm_deg < 0.0, "Sun & Planet must have opposite helix hands"
    assert summary.planet.twist_5mm_deg * summary.ring.twist_5mm_deg > 0.0, "Planet & Ring must have SAME helix hand"


def print_summary(summary: PlanetarySummary) -> None:
    print("=== Noah Phase 1B 7.0:1 Herringbone Planetary Gear Verification (ISO 21771) ===")
    print(f"m_t = {MT_MM:.4f} mm | m_n = {summary.mn_mm:.4f} mm | alpha_n = {ALPHA_N_DEG:.2f} deg | alpha_t = {summary.alpha_t_deg:.3f} deg")
    print(f"beta = {BETA_DEG:.2f} deg | alpha_wt = {summary.alpha_wt_deg:.3f} deg | a_std = {summary.a_std_mm:.3f} mm | a_work = {summary.a_work_mm:.4f} mm (PCD {summary.carrier_pcd_mm:.3f} mm)")
    print(f"Ratio = {summary.ratio:.2f}:1 | (Zs+Zr)/Np = {summary.assembly_quotient:.0f} | Adjacent planet tip clearance = {summary.planet_tip_clearance_mm:.3f} mm")
    print(f"Stator bolt wall (PCD {STATOR_BOLT_PCD_MM:.1f} vs Ring root): {summary.stator_wall_thickness_mm:.3f} mm (nominal), {summary.stator_wall_with_clear_mm:.3f} mm (with +{DEFAULT_RADIAL_CLEARANCE_MM:.2f} mm clearance)")
    print("-" * 96)
    print(f"{'Gear':<12} {'Z':>4} {'d (mm)':>9} {'db (mm)':>9} {'da (mm)':>9} {'df (mm)':>9} {'x_n':>7} {'x_t':>8} {'5mm Twist':>11}")
    print("-" * 96)
    for g in (summary.sun, summary.planet, summary.ring):
        print(
            f"{g.name:<12} {g.teeth:>4d} {g.d_mm:>9.3f} {g.db_mm:>9.3f} "
            f"{g.da_mm:>9.3f} {g.df_mm:>9.3f} {g.x_n:>+7.2f} {g.x_t:>+8.4f} {g.twist_5mm_deg:>+10.4f}°"
        )
    print("-" * 96)
    print("[PASS] All ISO 21771 geometric, coaxiality, helix-hand, and ICD wall checks passed.")


# ---------------------------------------------------------------------------
# Involute Tooth Profile Point Generation (mm, local gear frame)
# ---------------------------------------------------------------------------
def _involute_polar_points(
    r_base: float,
    r_start: float,
    r_end: float,
    num_pts: int = 8,
) -> List[Tuple[float, float]]:
    """Return [(r, inv_angle_rad), ...] from r_start to r_end."""
    pts: List[Tuple[float, float]] = []
    r0 = max(r_start, r_base)
    for i in range(num_pts):
        t = i / max(1, num_pts - 1)
        r = r0 + t * (r_end - r0)
        cos_a = min(1.0, max(-1.0, r_base / r))
        alpha = math.acos(cos_a)
        pts.append((r, involute(alpha)))
    return pts


def generate_gear_profile_loop_mm(
    spec: GearSpec,
    alpha_t_rad: float,
    phase_deg: float = 0.0,
    radial_clearance_mm: float = 0.0,
    involute_samples: int = 8,
) -> List[Tuple[float, float]]:
    """Generate a closed 2D tooth boundary [(x_mm, y_mm), ...] for external or internal gear."""
    r_pitch = spec.d_mm / 2.0
    r_base = spec.db_mm / 2.0
    alpha_n_rad = math.radians(ALPHA_N_DEG)

    if not spec.is_internal:
        r_tip = spec.da_mm / 2.0 - radial_clearance_mm
        r_root = spec.df_mm / 2.0 - radial_clearance_mm
        # Transverse circular tooth half-angle at pitch circle
        s_t = MT_MM * (math.pi / 2.0 + 2.0 * spec.x_n * math.tan(alpha_n_rad))
        half_tooth_pitch_rad = (s_t / 2.0) / r_pitch
        half_angle_base = half_tooth_pitch_rad + involute(alpha_t_rad)
    else:
        # Internal gear tooth space (cutout) shifted outward by radial_clearance_mm
        r_tip = spec.da_mm / 2.0 + radial_clearance_mm
        r_root = spec.df_mm / 2.0 + radial_clearance_mm
        # Space width at pitch circle matches mating external tooth thickness
        e_t = MT_MM * (math.pi / 2.0 + 2.0 * spec.x_n * math.tan(alpha_n_rad))
        half_space_pitch_rad = (e_t / 2.0) / r_pitch
        half_angle_base = half_space_pitch_rad + involute(alpha_t_rad)

    pitch_step = 2.0 * math.pi / spec.teeth
    phase_rad = math.radians(phase_deg)
    boundary: List[Tuple[float, float]] = []

    if not spec.is_internal:
        flank_pts = _involute_polar_points(r_base, max(r_root, r_base), r_tip, involute_samples)
        for i in range(spec.teeth):
            c = phase_rad + i * pitch_step
            # Right root transition if r_root < r_base
            if r_root < r_base:
                ang_r_root = c - half_angle_base
                boundary.append((r_root * math.cos(ang_r_root), r_root * math.sin(ang_r_root)))
            # Right flank (root/base -> tip)
            for r, inv_a in flank_pts:
                ang = c - (half_angle_base - inv_a)
                boundary.append((r * math.cos(ang), r * math.sin(ang)))
            # Left flank (tip -> root/base)
            for r, inv_a in reversed(flank_pts):
                ang = c + (half_angle_base - inv_a)
                boundary.append((r * math.cos(ang), r * math.sin(ang)))
            if r_root < r_base:
                ang_l_root = c + half_angle_base
                boundary.append((r_root * math.cos(ang_l_root), r_root * math.sin(ang_l_root)))
    else:
        # Internal gear: trace space pockets from r_tip (innermost) to r_root (outermost)
        flank_pts = _involute_polar_points(r_base, max(r_tip, r_base), r_root, involute_samples)
        for i in range(spec.teeth):
            c = phase_rad + i * pitch_step
            if r_tip < r_base:
                ang_r_tip = c - half_angle_base
                boundary.append((r_tip * math.cos(ang_r_tip), r_tip * math.sin(ang_r_tip)))
            for r, inv_a in flank_pts:
                ang = c - (half_angle_base - inv_a)
                boundary.append((r * math.cos(ang), r * math.sin(ang)))
            for r, inv_a in reversed(flank_pts):
                ang = c + (half_angle_base - inv_a)
                boundary.append((r * math.cos(ang), r * math.sin(ang)))
            if r_tip < r_base:
                ang_l_tip = c + half_angle_base
                boundary.append((r_tip * math.cos(ang_l_tip), r_tip * math.sin(ang_l_tip)))

    return boundary


# ---------------------------------------------------------------------------
# Fusion 360 Entrypoint (adsk.core / adsk.fusion imported inside run)
# ---------------------------------------------------------------------------
def _mm_to_cm(val_mm: float) -> float:
    return val_mm * 0.1


def _draw_closed_loop_cm(sketch, pts_mm: List[Tuple[float, float]], offset_x_mm: float = 0.0, offset_y_mm: float = 0.0):
    import adsk.core

    lines = sketch.sketchCurves.sketchLines
    n = len(pts_mm)
    p3d = [
        adsk.core.Point3D.create(_mm_to_cm(x + offset_x_mm), _mm_to_cm(y + offset_y_mm), 0.0)
        for x, y in pts_mm
    ]
    for idx in range(n):
        lines.addByTwoPoints(p3d[idx], p3d[(idx + 1) % n])


def _create_offset_plane(comp, z_mm: float):
    import adsk.core

    planes = comp.constructionPlanes
    plane_input = planes.createInput()
    plane_input.setByOffset(comp.xYConstructionPlane, adsk.core.ValueInput.createByReal(_mm_to_cm(z_mm)))
    return planes.add(plane_input)


def _find_ring_profile(sketch):
    """Select the outer annular profile using boundingBox span (safe when ID > OD/sqrt(2))."""
    best_prof = None
    best_span = -1.0
    for idx in range(sketch.profiles.count):
        prof = sketch.profiles.item(idx)
        bb = prof.boundingBox
        span = bb.maxPoint.x - bb.minPoint.x
        if span > best_span:
            best_span = span
            best_prof = prof
    return best_prof


def _build_herringbone_gear_body(
    comp,
    spec: GearSpec,
    alpha_t_rad: float,
    plane_bot,
    plane_mid,
    center_x_mm: float = 0.0,
    center_y_mm: float = 0.0,
    phase_deg: float = 0.0,
    radial_clearance_mm: float = 0.0,
    outer_ring_od_mm: float | None = None,
):
    import adsk.core
    import adsk.fusion

    sk_bot = comp.sketches.add(plane_bot)
    sk_mid = comp.sketches.add(plane_mid)

    pts_bot = generate_gear_profile_loop_mm(
        spec, alpha_t_rad, phase_deg=phase_deg, radial_clearance_mm=radial_clearance_mm
    )
    pts_mid = generate_gear_profile_loop_mm(
        spec, alpha_t_rad, phase_deg=phase_deg + spec.twist_5mm_deg, radial_clearance_mm=radial_clearance_mm
    )

    _draw_closed_loop_cm(sk_bot, pts_bot, center_x_mm, center_y_mm)
    _draw_closed_loop_cm(sk_mid, pts_mid, center_x_mm, center_y_mm)

    if outer_ring_od_mm is not None:
        r_outer_cm = _mm_to_cm(outer_ring_od_mm / 2.0)
        ctr_cm = adsk.core.Point3D.create(_mm_to_cm(center_x_mm), _mm_to_cm(center_y_mm), 0.0)
        sk_bot.sketchCurves.sketchCircles.addByCenterRadius(ctr_cm, r_outer_cm)
        sk_mid.sketchCurves.sketchCircles.addByCenterRadius(ctr_cm, r_outer_cm)
        prof_bot = _find_ring_profile(sk_bot)
        prof_mid = _find_ring_profile(sk_mid)
    else:
        prof_bot = sk_bot.profiles.item(0)
        prof_mid = sk_mid.profiles.item(0)

    lofts = comp.features.loftFeatures
    loft_input = lofts.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    loft_input.loftSections.add(prof_bot)
    loft_input.loftSections.add(prof_mid)
    loft_input.isSolid = True
    loft_feat = lofts.add(loft_input)
    body_lower = loft_feat.bodies.item(0)

    # Mirror across Z = +46.0 mm apex plane and join into a single herringbone body
    mirrors = comp.features.mirrorFeatures
    ents = adsk.core.ObjectCollection.create()
    ents.add(body_lower)
    mirror_feat = mirrors.add(mirrors.createInput(ents, plane_mid))
    body_upper = mirror_feat.bodies.item(0)

    combines = comp.features.combineFeatures
    tools = adsk.core.ObjectCollection.create()
    tools.add(body_upper)
    comb_input = combines.createInput(body_lower, tools)
    comb_input.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
    combines.add(comb_input)
    return body_lower


def _cut_center_bore(comp, plane_bot, center_x_mm: float, center_y_mm: float, bore_d_mm: float, depth_mm: float, target_body):
    import adsk.core
    import adsk.fusion

    sk = comp.sketches.add(plane_bot)
    ctr = adsk.core.Point3D.create(_mm_to_cm(center_x_mm), _mm_to_cm(center_y_mm), 0.0)
    sk.sketchCurves.sketchCircles.addByCenterRadius(ctr, _mm_to_cm(bore_d_mm / 2.0))

    extrudes = comp.features.extrudeFeatures
    ext_input = extrudes.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ext_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(_mm_to_cm(depth_mm)))
    ext_input.participantBodies = [target_body]
    extrudes.add(ext_input)


def run(context) -> None:  # noqa: ARG001
    ui = None
    try:
        import adsk.core
        import adsk.fusion

        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox("활성 Fusion 360 디자인 문서를 먼저 여세요.")
            return

        summary = compute_planetary_summary()
        verify_summary(summary)
        alpha_t_rad = math.radians(summary.alpha_t_deg)

        root_comp = design.rootComponent
        occ = root_comp.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        comp = occ.component
        comp.name = "Noah_1B_Herringbone_7to1"

        plane_mesh_bot = _create_offset_plane(comp, Z_MESH_START_MM)   # Z = +41.0 mm
        plane_apex = _create_offset_plane(comp, Z_APEX_SPLIT_MM)       # Z = +46.0 mm
        plane_mesh_top = _create_offset_plane(comp, Z_MESH_END_MM)     # Z = +51.0 mm
        plane_ring_bot = _create_offset_plane(comp, Z_RING_HOUSING_START_MM)  # Z = +38.0 mm

        # 1. Sun 12T at (0, 0)
        sun_body = _build_herringbone_gear_body(
            comp, summary.sun, alpha_t_rad, plane_mesh_bot, plane_apex,
            center_x_mm=0.0, center_y_mm=0.0, phase_deg=0.0,
        )
        _cut_center_bore(comp, plane_mesh_bot, 0.0, 0.0, SUN_BORE_DIAMETER_MM, TOTAL_FACE_WIDTH_MM, sun_body)
        sun_body.name = "Sun_12T"

        # 2. Planet 30T_1 at X = +a_work (19.125 mm), phase 180/Zp = 6.0 deg to mesh at X+
        planet_phase_deg = 180.0 / Z_PLANET
        planet_body = _build_herringbone_gear_body(
            comp, summary.planet, alpha_t_rad, plane_mesh_bot, plane_apex,
            center_x_mm=summary.a_work_mm, center_y_mm=0.0, phase_deg=planet_phase_deg,
        )
        _cut_center_bore(
            comp, plane_mesh_bot, summary.a_work_mm, 0.0,
            PLANET_BORE_DIAMETER_MM, TOTAL_FACE_WIDTH_MM, planet_body,
        )
        planet_body.name = "Planet_30T_1"

        # 3. Ring 72T (Z = +38..+54 housing, active mesh Z = +41..+51) split at Z = +46.0 mm
        ring_body = _build_herringbone_gear_body(
            comp, summary.ring, alpha_t_rad, plane_mesh_bot, plane_apex,
            center_x_mm=0.0, center_y_mm=0.0, phase_deg=0.0,
            radial_clearance_mm=DEFAULT_RADIAL_CLEARANCE_MM,
            outer_ring_od_mm=RING_OUTER_DIAMETER_MM,
        )

        # Extend lower & upper ring housing flanges (Z = 38..41 and Z = 51..54)
        for z_plane, ext_dist in ((plane_ring_bot, 3.0), (plane_mesh_top, 3.0)):
            sk_flange = comp.sketches.add(z_plane)
            ctr = adsk.core.Point3D.create(0.0, 0.0, 0.0)
            sk_flange.sketchCurves.sketchCircles.addByCenterRadius(ctr, _mm_to_cm(RING_OUTER_DIAMETER_MM / 2.0))
            sk_flange.sketchCurves.sketchCircles.addByCenterRadius(
                ctr, _mm_to_cm(summary.ring.da_mm / 2.0 + DEFAULT_RADIAL_CLEARANCE_MM)
            )
            prof_annular = _find_ring_profile(sk_flange)
            extrudes = comp.features.extrudeFeatures
            ext_in = extrudes.createInput(prof_annular, adsk.fusion.FeatureOperations.JoinFeatureOperation)
            ext_in.setDistanceExtent(False, adsk.core.ValueInput.createByReal(_mm_to_cm(ext_dist)))
            ext_in.participantBodies = [ring_body]
            extrudes.add(ext_in)

        splits = comp.features.splitBodyFeatures
        split_in = splits.createInput(ring_body, plane_apex, True)
        split_feat = splits.add(split_in)
        if split_feat.bodies.count >= 2:
            split_feat.bodies.item(0).name = "Ring_72T_Lower"
            split_feat.bodies.item(1).name = "Ring_72T_Upper"

        ui.messageBox(
            "Noah Phase 1B 7.0:1 헤링본 기어 세트 생성 완료!\n"
            f"- a' = {summary.a_work_mm:.4f} mm (PCD Ø{summary.carrier_pcd_mm:.2f} mm)\n"
            f"- Sun(+{summary.sun.twist_5mm_deg:.3f}°), Planet({summary.planet.twist_5mm_deg:.3f}°), Ring({summary.ring.twist_5mm_deg:.3f}°)"
        )
    except Exception as exc:  # noqa: BLE001
        if ui:
            ui.messageBox(f"Noah Herringbone Gear Script Error:\n{exc}")
        else:
            raise


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify Noah Phase 1B 7.0:1 herringbone planetary gear parameters (ISO 21771)."
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run strict geometric/ICD assertions and print the ISO 21771 gear table.",
    )
    _ = parser.parse_args(argv)

    summary = compute_planetary_summary()
    verify_summary(summary)
    print_summary(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
