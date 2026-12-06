"""Pre-verified cm-unit Fusion 360 ghostScript and showMeScript strings for Phase 6A (NOMAD v2.4)."""

from __future__ import annotations

from cad.cadpilot.common import FUSION_GHOST_HDR, FUSION_SHOWME_HDR

GHOST_6A1 = (
    FUSION_GHOST_HDR
    + """
def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    cg, tb = _ghost_init(design.rootComponent)

    base = _box(tb, 0.0, 0.0, 0.0, 0.8, 8.0, 8.0)
    j1 = _cyl_z(tb, 0.0, 0.0, 0.8, 5.8, 4.25)
    upper = _box(tb, 7.0, 0.0, 7.0, 9.0, 14.0, 2.4)
    fore = _box(tb, 19.0, 0.0, 9.5, 11.5, 12.0, 2.0)
    _add_ghost(cg, base, (120, 205, 155, 45))
    _add_ghost(cg, j1, (95, 165, 225, 40))
    _add_ghost(cg, upper, (220, 165, 95, 44))
    _add_ghost(cg, fore, (220, 165, 95, 44))
    if app.activeViewport:
        app.activeViewport.refresh()
"""
)

GHOST_6A2 = (
    FUSION_GHOST_HDR
    + """
def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    cg, tb = _ghost_init(design.rootComponent)

    tray = _box(tb, 0.0, 0.0, 0.0, 2.6, 8.0, 8.0)
    lid = _box(tb, 0.0, 0.0, 2.6, 2.9, 8.0, 8.0)
    _add_ghost(cg, tray, (95, 165, 225, 42))
    _add_ghost(cg, lid, (120, 205, 155, 45))
    if app.activeViewport:
        app.activeViewport.refresh()
"""
)

GHOST_6A3 = (
    FUSION_GHOST_HDR
    + """
def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    cg, tb = _ghost_init(design.rootComponent)

    adapter = _box(tb, 0.0, 0.0, 0.0, 1.0, 8.0, 8.0)
    jig = _box(tb, 11.5, 0.0, 0.0, 1.2, 9.0, 9.0)
    clamp = _box(tb, 11.5, 0.0, -4.5, 0.0, 9.0, 3.0)
    _add_ghost(cg, adapter, (120, 205, 155, 46))
    _add_ghost(cg, jig, (95, 165, 225, 42))
    _add_ghost(cg, clamp, (220, 165, 95, 42))
    if app.activeViewport:
        app.activeViewport.refresh()
"""
)

SHOWME_6A1 = [
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 0.0, 0.0, 0.0, 8.0, 8.0, 0.8, 'Arm_ModPort_Base')
    pts = [(dx, dy, 0.22) for dx in (-2.0, 2.0) for dy in (-2.0, 2.0)]
    _cut_circles(root, b, 0.8, pts, -0.8)
    _cut_circles(root, b, 0.0, [(0.0, -2.5, 0.253), (0.0, 2.5, 0.253)], 0.5)
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _cyl_body(root, 0.0, 0.0, 0.8, 4.4, 1.0, 'J1_Yaw_Mount')
    pts = [(3.8 * math.cos(math.radians(60 * k)), 3.8 * math.sin(math.radians(60 * k)), 0.17) for k in range(6)]
    _cut_circles(root, b, 1.8, pts, -1.0)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 0.0, 0.0, 6.0, 7.6, 5.2, 2.4, 'J2_Pitch_Yoke')
    pts = [(1.6 * math.cos(math.radians(30 + 60 * k)), 1.6 * math.sin(math.radians(30 + 60 * k)), 0.17) for k in range(6)]
    _cut_circles(root, b, 8.4, pts, -2.4)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 7.0, 0.0, 7.0, 14.0, 2.4, 2.0, 'Upper_Arm_Link')
    _cyl_body(root, 7.0, 0.0, 7.0, 1.1, 2.0, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    _cut_circles(root, b, 9.0, [(7.0, 0.0, 0.8075)], -2.0)
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 19.0, 0.0, 9.5, 12.0, 2.0, 1.8, 'Forearm_Link')
    _cyl_body(root, 14.0, 0.0, 9.5, 4.25, 1.2, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    _cut_circles(root, b, 11.3, [(19.0, 0.0, 0.7075)], -1.8)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 25.5, 0.0, 9.5, 4.0, 4.2, 3.0, 'Wrist_STS3215_Bracket')
    _cut_circles(root, b, 12.5, [(24.5, -1.2, 0.14), (24.5, 1.2, 0.14), (26.5, -1.2, 0.14), (26.5, 1.2, 0.14)], -3.0)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    _box_body(root, 28.5, -1.4, 9.8, 4.5, 0.8, 1.6, 'Gripper_Finger_R')
    _box_body(root, 28.5, 1.4, 9.8, 4.5, 0.8, 1.6, 'Gripper_Finger_L')
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    print('6A-1 bodies:', root.bRepBodies.count)
    if app.activeViewport:
        app.activeViewport.fit()
""",
]

SHOWME_6A2 = [
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 0.0, 0.0, 0.0, 8.0, 8.0, 2.6, 'Base_Power_Tray')
    _box_body(root, 0.0, 0.0, 2.6, 7.5, 7.5, -2.3, None, adsk.fusion.FeatureOperations.CutFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Base_Power_Tray')
    pl = _offset_yz(root, -4.0)
    sk = root.sketches.add(pl)
    sk.sketchCurves.sketchLines.addCenterPointRectangle(adsk.core.Point3D.create(-2.0, 1.2, 0), adsk.core.Point3D.create(-1.2, 1.7, 0))
    sk.sketchCurves.sketchLines.addCenterPointRectangle(adsk.core.Point3D.create(2.0, 1.2, 0), adsk.core.Point3D.create(2.7, 1.6, 0))
    coll = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        coll.add(p)
    ei = root.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.4))
    ei.participantBodies = [b]
    root.features.extrudeFeatures.add(ei)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Base_Power_Tray')
    _box_body(root, -2.5, -2.2, 0.3, 2.2, 1.4, 0.6, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Base_Power_Tray')
    for cy in (-1.5, 1.5):
        for dx in (-1.8, 1.8):
            _cyl_body(root, 0.8 + dx, cy, 0.3, 0.35, 0.5, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    pts = [(0.8 + dx, cy, 0.16) for cy in (-1.5, 1.5) for dx in (-1.8, 1.8)]
    _cut_circles(root, b, 0.8, pts, -0.5)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Base_Power_Tray')
    _box_body(root, 2.4, 2.2, 0.3, 2.2, 1.4, 0.5, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    _box_body(root, 3.85, 2.2, 1.4, 0.3, 0.8, 0.5, None, adsk.fusion.FeatureOperations.CutFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Base_Power_Tray')
    _box_body(root, 0.0, 0.4, 0.3, 7.2, 0.2, 1.6, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 0.0, 0.0, 2.6, 8.0, 8.0, 0.3, 'Power_Tray_Lid')
    pts = [(dx, dy, 0.17) for dx in (-3.4, 3.4) for dy in (-3.4, 3.4)]
    _cut_circles(root, b, 2.9, pts, -0.3)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    print('6A-2 bodies:', root.bRepBodies.count)
    if app.activeViewport:
        app.activeViewport.fit()
""",
]

SHOWME_6A3 = [
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    _box_body(root, 0.0, 0.0, 0.0, 8.0, 8.0, 1.0, 'SO101_ModPort_Adapter')
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'SO101_ModPort_Adapter')
    thru = [(dx, dy, 0.22) for dx in (-2.0, 2.0) for dy in (-2.0, 2.0)]
    cbore = [(dx, dy, 0.38) for dx in (-2.0, 2.0) for dy in (-2.0, 2.0)]
    _cut_circles(root, b, 1.0, thru, -1.0)
    _cut_circles(root, b, 1.0, cbore, -0.43)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'SO101_ModPort_Adapter')
    _cut_circles(root, b, 0.0, [(0.0, -2.5, 0.253), (0.0, 2.5, 0.253)], 0.5)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'SO101_ModPort_Adapter')
    pts = [(dx, dy, 0.20) for dx in (-1.5, 1.5) for dy in (-1.5, 1.5)]
    _cut_circles(root, b, 1.0, pts, -0.7)
    _cut_circles(root, b, 1.0, [(0.0, 0.0, 1.4)], -1.0)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _box_body(root, 11.5, 0.0, 0.0, 9.0, 9.0, 1.2, 'Desk_Clamp_Jig')
    m4 = [(11.5 + dx, dy, 0.28) for dx in (-2.0, 2.0) for dy in (-2.0, 2.0)]
    _cut_circles(root, b, 1.2, m4, -0.8)
    _cut_circles(root, b, 1.2, [(11.5, -2.5, 0.253), (11.5, 2.5, 0.253)], -0.5)
    if app.activeViewport:
        app.activeViewport.fit()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Desk_Clamp_Jig')
    _box_body(root, 15.25, 0.0, -4.5, 1.5, 9.0, 4.5, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    _box_body(root, 11.5, 0.0, -4.5, 9.0, 9.0, 1.2, None, adsk.fusion.FeatureOperations.JoinFeatureOperation, b)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    b = _find_body(root, 'Desk_Clamp_Jig')
    _cut_circles(root, b, -4.5, [(11.5, 0.0, 0.425)], 1.2)
    if app.activeViewport:
        app.activeViewport.refresh()
""",
    FUSION_SHOWME_HDR
    + """
def run(_context: str):
    app, _d, root = _init()
    print('6A-3 bodies:', root.bRepBodies.count)
    if app.activeViewport:
        app.activeViewport.fit()
""",
]
