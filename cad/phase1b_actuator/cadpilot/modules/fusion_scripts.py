"""Pre-verified cm-unit Fusion 360 ghostScript and showMeScript strings for Phase 1B."""

from __future__ import annotations

GHOST_1B1 = """import adsk.core, adsk.fusion

def _box(tb, cx, cy, z0, z1, w, d):
    return tb.createBox(
        adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(cx, cy, (z0 + z1) * 0.5),
            adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0),
            w, d, abs(z1 - z0),
        )
    )

def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    cgs = root.customGraphicsGroups
    for i in range(cgs.count - 1, -1, -1):
        if cgs.item(i).id == '__CADPILOT_GHOST__':
            cgs.item(i).deleteMe()
    cg = cgs.add()
    cg.id = '__CADPILOT_GHOST__'
    tb = adsk.fusion.TemporaryBRepManager.get()

    coupon = _box(tb, 0.0, 0.0, 0.0, 0.8, 8.0, 8.0)
    hole = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, -0.05), 2.35, adsk.core.Point3D.create(0, 0, 0.85), 2.35)
    tb.booleanOperation(coupon, hole, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    c1 = adsk.core.Color.create(110, 165, 225, 42)
    e1 = cg.addBRepBody(coupon)
    e1.color = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c1, c1, c1, c1, 0.2, 0.2)
    e1.isSelectable = False

    stator = tb.createCylinderOrCone(adsk.core.Point3D.create(9.5, 0, 0.0), 2.5, adsk.core.Point3D.create(9.5, 0, 2.0), 2.5)
    shaft = tb.createCylinderOrCone(adsk.core.Point3D.create(9.5, 0, -0.6), 0.25, adsk.core.Point3D.create(9.5, 0, 3.6), 0.25)
    c2 = adsk.core.Color.create(210, 145, 95, 50)
    eff2 = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c2, c2, c2, c2, 0.2, 0.22)
    for b in (stator, shaft):
        e = cg.addBRepBody(b)
        e.color = eff2
        e.isSelectable = False
    if app.activeViewport:
        app.activeViewport.refresh()
"""

GHOST_1B2 = """import adsk.core, adsk.fusion

def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    cgs = root.customGraphicsGroups
    for i in range(cgs.count - 1, -1, -1):
        if cgs.item(i).id == '__CADPILOT_GHOST__':
            cgs.item(i).deleteMe()
    cg = cgs.add()
    cg.id = '__CADPILOT_GHOST__'
    tb = adsk.fusion.TemporaryBRepManager.get()

    ring = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 3.05), 4.25, adsk.core.Point3D.create(0, 0, 4.25), 4.25)
    bore = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 3.00), 3.24, adsk.core.Point3D.create(0, 0, 4.30), 3.24)
    tb.booleanOperation(ring, bore, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    c_ring = adsk.core.Color.create(100, 160, 220, 38)
    er = cg.addBRepBody(ring)
    er.color = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c_ring, c_ring, c_ring, c_ring, 0.2, 0.2)
    er.isSelectable = False

    sun = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 3.05), 0.65, adsk.core.Point3D.create(0, 0, 4.25), 0.65)
    c_sun = adsk.core.Color.create(230, 140, 70, 58)
    es = cg.addBRepBody(sun)
    es.color = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c_sun, c_sun, c_sun, c_sun, 0.2, 0.25)
    es.isSelectable = False
    if app.activeViewport:
        app.activeViewport.refresh()
"""

GHOST_1B3 = """import adsk.core, adsk.fusion

def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    cgs = root.customGraphicsGroups
    for i in range(cgs.count - 1, -1, -1):
        if cgs.item(i).id == '__CADPILOT_GHOST__':
            cgs.item(i).deleteMe()
    cg = cgs.add()
    cg.id = '__CADPILOT_GHOST__'
    tb = adsk.fusion.TemporaryBRepManager.get()

    cap = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 4.25), 4.25, adsk.core.Point3D.create(0, 0, 5.0), 4.25)
    hole = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 4.20), 3.10, adsk.core.Point3D.create(0, 0, 5.05), 3.10)
    tb.booleanOperation(cap, hole, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    c_cap = adsk.core.Color.create(105, 165, 225, 38)
    ec = cg.addBRepBody(cap)
    ec.color = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c_cap, c_cap, c_cap, c_cap, 0.2, 0.2)
    ec.isSelectable = False

    hub = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 4.25), 2.499, adsk.core.Point3D.create(0, 0, 5.0), 2.499)
    pilot = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 5.0), 0.9975, adsk.core.Point3D.create(0, 0, 5.2), 0.9975)
    c_hub = adsk.core.Color.create(120, 200, 155, 52)
    eff = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c_hub, c_hub, c_hub, c_hub, 0.2, 0.24)
    for b in (hub, pilot):
        e = cg.addBRepBody(b)
        e.color = eff
        e.isSelectable = False
    if app.activeViewport:
        app.activeViewport.refresh()
"""

GHOST_1B4 = """import adsk.core, adsk.fusion

def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    cgs = root.customGraphicsGroups
    for i in range(cgs.count - 1, -1, -1):
        if cgs.item(i).id == '__CADPILOT_GHOST__':
            cgs.item(i).deleteMe()
    cg = cgs.add()
    cg.id = '__CADPILOT_GHOST__'
    tb = adsk.fusion.TemporaryBRepManager.get()

    cover = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 0.0), 4.25, adsk.core.Point3D.create(0, 0, 1.8), 4.25)
    c_cov = adsk.core.Color.create(95, 160, 225, 38)
    e1 = cg.addBRepBody(cover)
    e1.color = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c_cov, c_cov, c_cov, c_cov, 0.2, 0.2)
    e1.isSelectable = False

    housing = tb.createCylinderOrCone(adsk.core.Point3D.create(0, 0, 1.8), 4.25, adsk.core.Point3D.create(0, 0, 3.8), 4.25)
    c_hs = adsk.core.Color.create(160, 165, 175, 28)
    e2 = cg.addBRepBody(housing)
    e2.color = adsk.fusion.CustomGraphicsBasicMaterialColorEffect.create(c_hs, c_hs, c_hs, c_hs, 0.2, 0.16)
    e2.isSelectable = False
    if app.activeViewport:
        app.activeViewport.refresh()
"""

_COMMON_HDR = """import adsk.core, adsk.fusion, math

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
"""

SHOWME_1B1 = [
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(root.xYConstructionPlane)
    sk.name = 'Coupon_Base_Sk'
    sk.sketchCurves.sketchLines.addCenterPointRectangle(adsk.core.Point3D.create(0, 0, 0), adsk.core.Point3D.create(4.0, 4.0, 0))
    ext = root.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(0.8), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.bodies.item(0).name = 'Coupon_Base'
    if app.activeViewport:
        app.activeViewport.fit()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    body = _find_body(root, 'Coupon_Base')
    pl = _offset_plane(root, 0.8)
    sk = root.sketches.add(pl)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.5075)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.35)
    p_in = min(sk.profiles, key=lambda p: p.areaProperties().area)
    p_ring = _ring_profile(sk)
    c_thru = adsk.core.ObjectCollection.create()
    c_thru.add(p_in)
    ei1 = root.features.extrudeFeatures.createInput(c_thru, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei1.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.8))
    ei1.participantBodies = [body]
    root.features.extrudeFeatures.add(ei1)
    ei2 = root.features.extrudeFeatures.createInput(p_ring, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei2.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.62))
    ei2.participantBodies = [body]
    root.features.extrudeFeatures.add(ei2)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    body = _find_body(root, 'Coupon_Base')
    pl = _offset_plane(root, 0.8)
    sk = root.sketches.add(pl)
    for x, d in [(-1.8, 1.010), (0.0, 1.015), (1.8, 1.020)]:
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(x, 3.2, 0), d * 0.5)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.42))
    ei.participantBodies = [body]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    body = _find_body(root, 'Coupon_Base')
    pl = _offset_plane(root, 0.8)
    sk = root.sketches.add(pl)
    for x, d in [(-1.4, 0.505), (0.0, 0.507), (1.4, 0.510)]:
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(x, -3.2, 0), d * 0.5)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.80))
    ei.participantBodies = [body]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    body = _find_body(root, 'Coupon_Base')
    pl_boss = _offset_plane(root, 0.8)
    sk_b = root.sketches.add(pl_boss)
    for x in (-3.2, 3.2):
        sk_b.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(x, 0, 0), 0.45)
    cb = adsk.core.ObjectCollection.create()
    for p in sk_b.profiles:
        cb.add(p)
    eb = root.features.extrudeFeatures.createInput(cb, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    eb.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.4))
    eb.participantBodies = [body]
    root.features.extrudeFeatures.add(eb)
    pl_top = _offset_plane(root, 1.2)
    sk_h = root.sketches.add(pl_top)
    for x in (-3.2, 3.2):
        sk_h.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(x, 0, 0), 0.20)
    ch = adsk.core.ObjectCollection.create()
    for p in sk_h.profiles:
        ch.add(p)
    eh = root.features.extrudeFeatures.createInput(ch, adsk.fusion.FeatureOperations.CutFeatureOperation)
    eh.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.70))
    eh.participantBodies = [body]
    root.features.extrudeFeatures.add(eh)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    body = _find_body(root, 'Coupon_Base')
    edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        p0, p1 = e.startVertex.geometry, e.endVertex.geometry
        if abs(p0.z - 1.2) < 1e-3 and abs(p1.z - 1.2) < 1e-3 and abs(e.length - 2.0 * math.pi * 0.20) < 0.05:
            edges.add(e)
    if edges.count > 0:
        ci = root.features.chamferFeatures.createInput2()
        ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, adsk.core.ValueInput.createByReal(0.05), False)
        root.features.chamferFeatures.add(ci)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(root.xYConstructionPlane)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(9.5, 0, 0), 2.5)
    ext = root.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(2.0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    motor = ext.bodies.item(0)
    motor.name = 'Motor_5010_Ref'
    sk_s = root.sketches.add(root.xYConstructionPlane)
    sk_s.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(9.5, 0, 0), 0.25)
    ei_f = root.features.extrudeFeatures.createInput(sk_s.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation)
    ei_f.setDistanceExtent(False, adsk.core.ValueInput.createByReal(3.6))
    ei_f.participantBodies = [motor]
    root.features.extrudeFeatures.add(ei_f)
    ei_r = root.features.extrudeFeatures.createInput(sk_s.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation)
    ei_r.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.4))
    ei_r.participantBodies = [motor]
    root.features.extrudeFeatures.add(ei_r)
    if app.activeViewport:
        app.activeViewport.fit()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, _root = _init()
    if app.activeViewport:
        app.activeViewport.fit()
""",
]

SHOWME_1B2_STEP1 = (
    _COMMON_HDR
    + """
def _gear_pts_cm(z_teeth, mt_mm, xn, is_int=False, n_inv=10):
    alpha_n = math.radians(20.0)
    beta = math.radians(22.0)
    mn = mt_mm * math.cos(beta)
    alpha_t = math.atan(math.tan(alpha_n) / math.cos(beta))
    rp = 0.5 * mt_mm * z_teeth
    rb = rp * math.cos(alpha_t)
    sign = -1.0 if is_int else 1.0
    ra = rp + (1.0 + sign * xn) * mn
    rf = rp - (1.25 - sign * xn) * mn
    if is_int:
        ra, rf = rf, ra
    inv_a = math.tan(alpha_t) - alpha_t
    half_t = (math.pi / (2.0 * z_teeth)) + (2.0 * xn * math.tan(alpha_n) / z_teeth)
    if is_int:
        half_t = (math.pi / z_teeth) - half_t
    pts = []
    for k in range(z_teeth):
        ang0 = 2.0 * math.pi * k / z_teeth
        r_start = max(rb + 0.02, rf if not is_int else ra)
        r_end = ra if not is_int else rf
        right = []
        for i in range(n_inv):
            r = r_start + (r_end - r_start) * i / (n_inv - 1)
            phi = math.acos(min(1.0, rb / r))
            inv_p = math.tan(phi) - phi
            th = ang0 - half_t - (inv_p - inv_a)
            right.append((r * 0.1 * math.cos(th), r * 0.1 * math.sin(th)))
        left = [(x, -y) for x, y in reversed(right)]
        for x, y in right:
            pts.append(adsk.core.Point3D.create(x, y, 0))
        if abs(r_start - (rf if not is_int else ra)) > 0.05:
            r_root = (rf if not is_int else ra) * 0.1
            pts.append(adsk.core.Point3D.create(r_root * math.cos(ang0 + half_t), r_root * math.sin(ang0 + half_t), 0))
        for x, y in left:
            c, s = math.cos(2.0 * ang0), math.sin(2.0 * ang0)
            pts.append(adsk.core.Point3D.create(x * c - y * s, x * s + y * c, 0))
    return pts

def _loft_half(root, z_teeth, mt_mm, xn, z0_mm, z1_mm, twist_deg, is_int=False, bore_mm=None, od_mm=None):
    pts = _gear_pts_cm(z_teeth, mt_mm, xn, is_int=is_int)
    def _mk(z_mm, rot_deg):
        sk = root.sketches.add(_offset_plane(root, z_mm * 0.1))
        oc = adsk.core.ObjectCollection.create()
        rad = math.radians(rot_deg)
        c, s = math.cos(rad), math.sin(rad)
        for p in pts:
            oc.add(adsk.core.Point3D.create(p.x * c - p.y * s, p.x * s + p.y * c, 0))
        oc.add(oc.item(0))
        sk.sketchCurves.sketchFittedSplines.add(oc)
        if bore_mm:
            sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), bore_mm * 0.05)
        if od_mm:
            sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), od_mm * 0.05)
        return _ring_profile(sk)
    p0 = _mk(z0_mm, 0.0)
    p1 = _mk(z1_mm, twist_deg)
    li = root.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    li.loftSections.add(p0)
    li.loftSections.add(p1)
    li.isSolid = True
    return root.features.loftFeatures.add(li).bodies.item(0)

def _combine(root, target, tool):
    tc = adsk.core.ObjectCollection.create()
    tc.add(tool)
    ci = root.features.combineFeatures.createInput(target, tc)
    ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
    root.features.combineFeatures.add(ci)

def run(_context: str):
    app, _d, root = _init()
    tan_b = math.tan(math.radians(22.0))
    tw_s = math.degrees(5.0 * tan_b / 5.4)
    tw_p = -math.degrees(5.0 * tan_b / 13.5)
    tw_r = math.degrees(5.0 * tan_b / 32.4)
    s1 = _loft_half(root, 12, 0.90, 0.28, 41.0, 46.0, tw_s, bore_mm=5.05)
    s2 = _loft_half(root, 12, 0.90, 0.28, 51.0, 46.0, tw_s, bore_mm=5.05)
    _combine(root, s1, s2)
    s1.name = 'Sun_12T'
    p1 = _loft_half(root, 30, 0.90, 0.0, 41.0, 46.0, tw_p, bore_mm=5.05)
    p2 = _loft_half(root, 30, 0.90, 0.0, 51.0, 46.0, tw_p, bore_mm=5.05)
    _combine(root, p1, p2)
    mv = adsk.core.ObjectCollection.create()
    mv.add(p1)
    xf = adsk.core.Matrix3D.create()
    xf.translation = adsk.core.Vector3D.create(1.9125, 0, 0)
    mi = root.features.moveFeatures.createInput2(mv)
    mi.defineAsFreeMove(xf)
    root.features.moveFeatures.add(mi)
    p1.name = 'Planet_30T_1'
    rl = _loft_half(root, 72, 0.90, 0.28, 38.0, 46.0, tw_r, is_int=True, od_mm=85.0)
    rl.name = 'Ring_72T_Lower'
    ru = _loft_half(root, 72, 0.90, 0.28, 54.0, 46.0, tw_r, is_int=True, od_mm=85.0)
    ru.name = 'Ring_72T_Upper'
    if app.activeViewport:
        app.activeViewport.fit()
"""
)

SHOWME_1B2 = [
    SHOWME_1B2_STEP1,
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sun = _find_body(root, 'Sun_12T')
    sk = root.sketches.add(_offset_plane(root, 4.1))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 0.65)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 0.2525)
    ei = root.features.extrudeFeatures.createInput(_ring_profile(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.4))
    ei.participantBodies = [sun]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sun = _find_body(root, 'Sun_12T')
    pi = root.constructionPlanes.createInput()
    pi.setByOffset(root.yZConstructionPlane, adsk.core.ValueInput.createByReal(0.7))
    sk = root.sketches.add(root.constructionPlanes.add(pi))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(-3.9, 0, 0), 0.15)
    ei = root.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.5))
    ei.participantBodies = [sun]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    pl_body = _find_body(root, 'Planet_30T_1')
    for z_cm, dist in [(5.1, -0.4), (4.1, 0.4)]:
        sk = root.sketches.add(_offset_plane(root, z_cm))
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(1.9125, 0, 0), 0.5075)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(1.9125, 0, 0), 0.2525)
        ei = root.features.extrudeFeatures.createInput(_ring_profile(sk), adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(dist))
        ei.participantBodies = [pl_body]
        root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    pl_body = _find_body(root, 'Planet_30T_1')
    ents = adsk.core.ObjectCollection.create()
    ents.add(pl_body)
    ci = root.features.circularPatternFeatures.createInput(ents, root.zConstructionAxis)
    ci.quantity = adsk.core.ValueInput.createByReal(3)
    ci.totalAngle = adsk.core.ValueInput.createByReal(math.radians(360))
    ci.isSymmetric = False
    root.features.circularPatternFeatures.add(ci)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    r1, r2 = _find_body(root, 'Ring_72T_Lower'), _find_body(root, 'Ring_72T_Upper')
    sk = root.sketches.add(_offset_plane(root, 5.4))
    for k in range(6):
        a = math.radians(60.0 * k)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(3.8 * math.cos(a), 3.8 * math.sin(a), 0), 0.17)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-1.6))
    ei.participantBodies = [r1, r2]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    r1, r2 = _find_body(root, 'Ring_72T_Lower'), _find_body(root, 'Ring_72T_Upper')
    sk = root.sketches.add(_offset_plane(root, 4.6))
    for deg in (30.0, 210.0):
        a = math.radians(deg)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(3.8 * math.cos(a), 3.8 * math.sin(a), 0), 0.104)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    for target, dist in [(r1, -0.4), (r2, 0.4)]:
        ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(dist))
        ei.participantBodies = [target]
        root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, _root = _init()
    if app.activeViewport:
        app.activeViewport.fit()
""",
]

SHOWME_1B3 = [
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(_offset_plane(root, 5.15))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.40)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 0.80)
    ext = root.features.extrudeFeatures.addSimple(_ring_profile(sk), adsk.core.ValueInput.createByReal(0.40), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.bodies.item(0).name = 'Planet_Carrier'
    if app.activeViewport:
        app.activeViewport.fit()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    car = _find_body(root, 'Planet_Carrier')
    sk_b = root.sketches.add(_offset_plane(root, 5.15))
    for k in range(3):
        a = math.radians(120.0 * k)
        sk_b.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(1.912 * math.cos(a), 1.912 * math.sin(a), 0), 0.33)
    cb = adsk.core.ObjectCollection.create()
    for p in sk_b.profiles:
        cb.add(p)
    eb = root.features.extrudeFeatures.createInput(cb, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    eb.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.05))
    eb.participantBodies = [car]
    root.features.extrudeFeatures.add(eb)
    sk_p = root.sketches.add(_offset_plane(root, 5.55))
    for k in range(3):
        a = math.radians(120.0 * k)
        sk_p.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(1.912 * math.cos(a), 1.912 * math.sin(a), 0), 0.2535)
    cp = adsk.core.ObjectCollection.create()
    for p in sk_p.profiles:
        cp.add(p)
    ep = root.features.extrudeFeatures.createInput(cp, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ep.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.45))
    ep.participantBodies = [car]
    root.features.extrudeFeatures.add(ep)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(_offset_plane(root, 5.40))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 4.25)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.35)
    ext = root.features.extrudeFeatures.addSimple(_ring_profile(sk), adsk.core.ValueInput.createByReal(1.40), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.bodies.item(0).name = 'Output_Bearing_Cap'
    if app.activeViewport:
        app.activeViewport.fit()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    cap = _find_body(root, 'Output_Bearing_Cap')
    sk = root.sketches.add(_offset_plane(root, 5.40))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.5075)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.35)
    ei = root.features.extrudeFeatures.createInput(_ring_profile(sk), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(1.35))
    ei.participantBodies = [cap]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    cap = _find_body(root, 'Output_Bearing_Cap')
    sk = root.sketches.add(_offset_plane(root, 6.80))
    for k in range(6):
        a = math.radians(60.0 * k)
        cx, cy = 3.8 * math.cos(a), 3.8 * math.sin(a)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cx, cy, 0), 0.17)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cx, cy, 0), 0.30)
    c_in = adsk.core.ObjectCollection.create()
    c_cb = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        w = p.boundingBox.maxPoint.x - p.boundingBox.minPoint.x
        if w < 0.45:
            c_in.add(p)
        else:
            c_cb.add(p)
    e1 = root.features.extrudeFeatures.createInput(c_in, adsk.fusion.FeatureOperations.CutFeatureOperation)
    e1.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-1.40))
    e1.participantBodies = [cap]
    root.features.extrudeFeatures.add(e1)
    e2 = root.features.extrudeFeatures.createInput(c_cb, adsk.fusion.FeatureOperations.CutFeatureOperation)
    e2.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.33))
    e2.participantBodies = [cap]
    root.features.extrudeFeatures.add(e2)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(_offset_plane(root, 5.55))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 1.999)
    ext = root.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(1.25), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    hub = ext.bodies.item(0)
    hub.name = 'Output_Hub'
    sk_p = root.sketches.add(_offset_plane(root, 6.80))
    sk_p.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 0.9975)
    ep = root.features.extrudeFeatures.createInput(sk_p.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation)
    ep.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.20))
    ep.participantBodies = [hub]
    root.features.extrudeFeatures.add(ep)
    if app.activeViewport:
        app.activeViewport.fit()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    hub = _find_body(root, 'Output_Hub')
    sk = root.sketches.add(_offset_plane(root, 6.80))
    for k in range(6):
        a = math.radians(30.0 + 60.0 * k)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(1.6 * math.cos(a), 1.6 * math.sin(a), 0), 0.20)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.65))
    ei.participantBodies = [hub]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(_offset_plane(root, 6.05))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.15)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.005)
    ext = root.features.extrudeFeatures.addSimple(_ring_profile(sk), adsk.core.ValueInput.createByReal(0.10), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.bodies.item(0).name = 'Preload_Spacer_Inner'
    if app.activeViewport:
        app.activeViewport.fit()
""",
]

SHOWME_1B4 = [
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(root.xYConstructionPlane)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 4.25)
    ext = root.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(1.80), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.bodies.item(0).name = 'Rear_PCB_Cover'
    if app.activeViewport:
        app.activeViewport.fit()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    cov = _find_body(root, 'Rear_PCB_Cover')
    sk = root.sketches.add(_offset_plane(root, 1.80))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.72)
    ei = root.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-1.55))
    ei.participantBodies = [cov]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    cov = _find_body(root, 'Rear_PCB_Cover')
    sk = root.sketches.add(_offset_plane(root, 0.25))
    for sx in (-1.6263, 1.6263):
        for sy in (-1.6263, 1.6263):
            sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.40)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.95))
    ei.participantBodies = [cov]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    cov = _find_body(root, 'Rear_PCB_Cover')
    sk = root.sketches.add(_offset_plane(root, 1.20))
    for sx in (-1.6263, 1.6263):
        for sy in (-1.6263, 1.6263):
            sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.20)
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.60))
    ei.participantBodies = [cov]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    cov = _find_body(root, 'Rear_PCB_Cover')
    sk = root.sketches.add(root.xZConstructionPlane)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(adsk.core.Point3D.create(-4.3, -1.6, 0), adsk.core.Point3D.create(-2.6, -0.2, 0))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(adsk.core.Point3D.create(2.6, -1.6, 0), adsk.core.Point3D.create(4.3, -0.2, 0))
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setSymmetricExtent(adsk.core.ValueInput.createByReal(0.9), True)
    ei.participantBodies = [cov]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    cov = _find_body(root, 'Rear_PCB_Cover')
    pi = root.constructionPlanes.createInput()
    pi.setByOffset(root.yZConstructionPlane, adsk.core.ValueInput.createByReal(-4.30))
    sk = root.sketches.add(root.constructionPlanes.add(pi))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(adsk.core.Point3D.create(-1.25, 0.4692 - 0.6, 0), adsk.core.Point3D.create(-0.55, 0.4692 + 0.6, 0))
    ei = root.features.extrudeFeatures.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(1.6))
    ei.participantBodies = [cov]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(_offset_plane(root, 1.80))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 4.25)
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.65)
    ext = root.features.extrudeFeatures.addSimple(_ring_profile(sk), adsk.core.ValueInput.createByReal(2.00), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.bodies.item(0).name = 'Motor_Stator_Housing'
    if app.activeViewport:
        app.activeViewport.fit()
""",
    _COMMON_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    sk = root.sketches.add(_offset_plane(root, 1.20))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), 2.70)
    ext = root.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(0.16), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.bodies.item(0).name = 'Board1_Ref'
    if app.activeViewport:
        app.activeViewport.fit()
""",
]
