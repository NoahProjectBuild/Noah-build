"""Pre-verified cm-unit Fusion 360 ghostScript and showMeScript strings for Phase 3B (NOMAD v2.4)."""

from __future__ import annotations

from cad.cadpilot.common import FUSION_GHOST_HDR, FUSION_SHOWME_HDR

GHOST_3B1 = (
    FUSION_GHOST_HDR
    + """
def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    cg, tb = _ghost_init(design.rootComponent)

    for sy in (-7.0, 7.0):
        for sz in (-3.8, 3.8):
            _add_ghost(cg, _box(tb, 0.0, sy, sz - 0.75, sz + 0.75, 20.0, 1.5), (120, 130, 145, 42))
    for sx in (-10.0, 10.0):
        _add_ghost(cg, _box(tb, sx, 0.0, -4.5, 4.5, 0.8, 17.0), (95, 165, 225, 40))
    for sx in (-20.4, 20.4):
        for sy in (-7.0, 7.0):
            _add_ghost(cg, _cyl_x(tb, sx - 2.5, sx + 2.5, sy, 0.0, 4.25), (220, 165, 95, 36))
    if app.activeViewport:
        app.activeViewport.refresh()
"""
)

GHOST_3B2 = (
    FUSION_GHOST_HDR
    + """
def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    cg, tb = _ghost_init(design.rootComponent)

    belly = _box(tb, 0.0, 0.0, -5.75, -4.55, 18.0, 12.0)
    cradle = _box(tb, 0.0, 0.0, -4.55, -1.0, 14.0, 8.0)
    tray = _box(tb, 0.0, 0.0, 0.0, 0.3, 18.6, 12.0)
    _add_ghost(cg, belly, (95, 165, 225, 38))
    _add_ghost(cg, cradle, (120, 205, 155, 46))
    _add_ghost(cg, tray, (215, 165, 95, 42))
    if app.activeViewport:
        app.activeViewport.refresh()
"""
)

GHOST_3B3 = (
    FUSION_GHOST_HDR
    + """
def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    cg, tb = _ghost_init(design.rootComponent)

    modport = _box(tb, 3.0, 0.0, 4.4, 5.2, 8.0, 8.0)
    bridge = _box(tb, -5.5, 0.0, 4.4, 5.2, 6.0, 11.0)
    boom = _box(tb, 17.5, 0.0, 3.05, 4.55, 15.0, 1.5)
    oakd = _box(tb, 27.0, 0.0, 0.8, 2.8, 3.2, 9.1)
    _add_ghost(cg, modport, (120, 205, 155, 48))
    _add_ghost(cg, bridge, (95, 165, 225, 40))
    _add_ghost(cg, boom, (140, 150, 165, 40))
    _add_ghost(cg, oakd, (230, 150, 80, 50))
    if app.activeViewport:
        app.activeViewport.refresh()
"""
)

SHOWME_3B1 = [
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    idx = 1
    for sy in (-7.0, 7.0):
        for sz in (-3.8, 3.8):
            _box_body(root, 0.0, sy, sz - 0.75, 20.0, 1.5, 1.5, f'Rail_1515_{idx}')
            idx += 1
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    for i, (cx, cz) in enumerate([(-8.5, 3.8), (-5.0, -3.8), (1.0, 3.8), (5.0, 3.8)], 1):
        _box_body(root, cx, 0.0, cz - 0.75, 1.5, 12.5, 1.5, f'Crossbar_1515_{i}')
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    for tag, sx in (('Front', 10.0), ('Rear', -10.0)):
        _box_body(root, sx, 0.0, -4.6, 0.8, 17.5, 9.2, f'Bulkhead_{tag}')
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    for tag, sx, d in (('Front', 10.4, -0.25), ('Rear', -10.4, 0.25)):
        b = _find_body(root, f'Bulkhead_{tag}')
        pl = _offset_yz(root, sx)
        sk = root.sketches.add(pl)
        for sy in (-7.0, 7.0):
            sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(sy, 0.0, 0), 4.27)
        coll = adsk.core.ObjectCollection.create()
        for p in sk.profiles:
            coll.add(p)
        ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(d))
        ei.participantBodies = [b]
        root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    for tag, sx in (('Front', 10.55), ('Rear', -10.55)):
        _box_body(root, sx, 0.0, -4.6, 0.3, 17.5, 9.2, f'CF_Backing_{tag}')
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    for tag, sx in (('FL', 20.4), ('RL', -20.4)):
        b = _box_body(root, sx, 7.0, -4.5, 4.0, 8.8, 9.0, f'Hip_Cradle_{tag}')
        pl = _offset_yz(root, sx + 2.0)
        sk = root.sketches.add(pl)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(7.0, 0.0, 0), 2.6075)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(7.0, 0.0, 0), 2.35)
        ei = root.features.extrudeFeatures.createInput(_ring_profile(sk), adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-0.72))
        ei.participantBodies = [b]
        root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Bulkhead_Front')
    _box_body(root, 9.4, 0.0, -4.5, 0.4, 10.0, 9.0, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    print('3B-1 bodies:', root.bRepBodies.count)
    if app.activeViewport:
        app.activeViewport.fit()
""",
]

SHOWME_3B2 = [
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 0.0, 0.0, -5.75, 18.0, 12.0, 0.4, 'Drop_Belly_Base')
    _box_body(root, 0.0, -5.75, -5.35, 18.0, 0.5, 1.2, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    _box_body(root, 0.0, 5.75, -5.35, 18.0, 0.5, 1.2, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    _box_body(root, 0.0, -4.2, -5.35, 16.0, 0.8, 0.6, 'Slide_Rail_R')
    _box_body(root, 0.0, 4.2, -5.35, 16.0, 0.8, 0.6, 'Slide_Rail_L')
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, -3.2, 0.0, -4.75, 11.0, 7.6, 0.4, 'Battery_Slide_Cradle')
    _box_body(root, -3.2, -3.6, -4.35, 11.0, 0.4, 2.2, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    _box_body(root, -3.2, 3.6, -4.35, 11.0, 0.4, 2.2, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Battery_Slide_Cradle')
    _box_body(root, -3.2, -3.6, -3.5, 1.4, 0.6, 0.6, None, adsk.fusion.FeatureOperations.CutFeatureOperation, b)
    _box_body(root, -3.2, 3.6, -3.5, 1.4, 0.6, 0.6, None, adsk.fusion.FeatureOperations.CutFeatureOperation, b)
    _cut_circles(root, b, -4.35, [(-6.2, -2.0, 0.17), (-6.2, 2.0, 0.17), (-0.2, -2.0, 0.17), (-0.2, 2.0, 0.17)], -0.4)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    _box_body(root, 0.0, 0.0, 0.0, 18.6, 12.0, 0.3, 'Avionics_Tray')
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Avionics_Tray')
    for dx in (-2.45, 2.45):
        for dy in (-2.9, 2.9):
            _cyl_body(root, 3.0 + dx, dy, 0.3, 0.35, 0.5, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    pts = [(3.0 + dx, dy, 0.16) for dx in (-2.45, 2.45) for dy in (-2.9, 2.9)]
    _cut_circles(root, b, 0.8, pts, -0.5)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Avionics_Tray')
    _box_body(root, -5.0, -3.5, 0.3, 6.0, 3.2, 0.4, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    _box_body(root, 0.0, 0.0, 0.3, 3.0, 3.0, 0.5, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    print('3B-2 bodies:', root.bRepBodies.count)
    if app.activeViewport:
        app.activeViewport.fit()
""",
]

SHOWME_3B3 = [
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    _box_body(root, 3.0, 0.0, 4.4, 8.0, 8.0, 0.8, 'ModPort_B_Deck')
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'ModPort_B_Deck')
    pts = [(3.0 + dx, dy, 0.28) for dx in (-2.0, 2.0) for dy in (-2.0, 2.0)]
    _cut_circles(root, b, 5.2, pts, -0.6)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'ModPort_B_Deck')
    _cut_circles(root, b, 5.2, [(3.0, -2.5, 0.253), (3.0, 2.5, 0.253)], -0.5)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, -5.5, 0.0, 4.4, 6.0, 11.0, 0.8, 'Service_Bridge')
    _cut_circles(root, b, 5.2, [(-7.0, 0.0, 1.11)], -0.8)
    _box_body(root, -4.4, -3.0, 5.2, 1.6, 1.0, -0.8, None, adsk.fusion.FeatureOperations.CutFeatureOperation, b)
    _box_body(root, -4.4, 3.0, 5.2, 1.4, 0.8, -0.8, None, adsk.fusion.FeatureOperations.CutFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    _box_body(root, 17.5, 0.0, 3.05, 15.0, 1.5, 1.5, 'CamB_Boom_1515')
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 27.0, 0.0, 0.8, 3.4, 9.6, 2.4, 'OAKD_Tilt_Cradle')
    _box_body(root, 27.0, 0.0, 3.2, 3.0, 2.4, 1.2, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    _box_body(root, 28.85, 0.0, 0.8, 0.3, 9.8, 2.4, 'CamB_TPU_Bumper')
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    print('3B-3 bodies:', root.bRepBodies.count)
    if app.activeViewport:
        app.activeViewport.fit()
""",
]
