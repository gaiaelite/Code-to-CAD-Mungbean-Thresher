"""PHASE 2 PROTOTYPE — INCUBATED/FROZEN (see prototypes/phase2_variants/README.md).

Gasoline/diesel engine drive variant (Phase 7, interface per spec Q8/Q9).

Interchangeable with the motor variant: a small engine (GX-class envelope)
sits on a slotted mount plate carried by extension rails welded to the
frame's right bottom beam, its crankshaft along X in the common belt plane
(X=1060-1085, same as the driven pulley), driving the drum shaft by V-belt.
Tensioning is by sliding the engine in its mount slots (along Y) with jack
bolts. Not part of the main assembly - build/verify standalone
(prototypes/phase2_variants/check_variants.py) or swap in place of the motor
mount. Incubated for Phase 2 prototype testing: excluded from CI, the main
geometry gate, BOM and exports; do not edit for main-assembly changes.
The engine block/tank/starter are a bought-unit envelope for fit checking,
like the motor envelope in motor_mount.py.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "thresher_cad"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import cadquery as cq
import config as cfg
from cq_helpers import angle_beam
from motor_mount import _belt_loop

_SHAFT_R = 10.0  # Ø20 engine crankshaft stub
_PULLEY_X = cfg.L + 60.0  # 1060, aligned with driven pulley (motor_mount)


def _annulus_x(x_start, length, r_out, r_in, cy, cz):
    return (
        cq.Workplane("YZ")
        .circle(r_out)
        .circle(r_in)
        .extrude(length)
        .translate((x_start, cy, cz))
    )


def _cylinder_x(x_start, length, radius, cy, cz):
    return (
        cq.Workplane("YZ")
        .circle(radius)
        .extrude(length)
        .translate((x_start, cy, cz))
    )


def build_engine_drive():
    shaft_cy, shaft_cz = cfg.ENGINE_SHAFT_Y, cfg.ENGINE_SHAFT_Z

    # Extension rails from the frame right face (X=1000) to under the engine,
    # with welded mounting plates at their inner ends (overlap the frame
    # bottom side beam as the weld joint).
    mount = None
    for rail_y in (340.0, 580.0):
        rail = angle_beam(285.0, cfg.ANGLE_LEG, cfg.ANGLE_LEG, "X", ("-", "-")).translate(
            (1000.0 + 285.0 / 2.0, rail_y, 125.0)
        )
        mount_plate = cq.Workplane("XY").box(8.0, 120.0, 160.0).translate(
            (996.0, rail_y, 120.0)
        )
        piece = rail.union(mount_plate)
        mount = piece if mount is None else mount.union(piece)

    # Slotted engine mount plate (slots along Y for belt tensioning)
    plate = cq.Workplane("XY").box(245.0, 320.0, 8.0).translate((1162.5, shaft_cy, 154.0))
    for sx in (1150.0, 1250.0):
        for sy in (360.0, 560.0):
            slot = (
                cq.Workplane("XY")
                .workplane(offset=148.0)
                .center(sx, sy)
                .slot2D(60.0, 14.0, 90.0)
                .extrude(20.0)
            )
            plate = plate.cut(slot)
    mount = mount.union(plate)

    # Engine feet at the slot centres
    for fx in (1150.0, 1250.0):
        for fy in (360.0, 560.0):
            foot = cq.Workplane("XY").box(60.0, 60.0, 22.0).translate((fx, fy, 169.0))
            mount = mount.union(foot)

    # Engine envelope: block + top tank (overlapped into block) + recoil starter.
    # Block/tank centred at Y=405 (shaft at Y=460 passes through the block face)
    # so the block clears the frame motor tie bar (Y560-610) now raised to Z=300.
    block = cq.Workplane("XY").box(190.0, 300.0, 300.0).translate((1190.0, 405.0, 330.0))
    tank = cq.Workplane("XY").box(170.0, 240.0, 120.0).translate((1190.0, 405.0, 530.0))
    starter = _annulus_x(_PULLEY_X + 25.0, 25.0, 90.0, _SHAFT_R, shaft_cy, shaft_cz)
    engine = block.union(tank).union(starter)

    # Crankshaft stub + drive pulley (Ø75, same belt plane as driven pulley)
    shaft = _cylinder_x(_PULLEY_X - 15.0, 65.0, _SHAFT_R, shaft_cy, shaft_cz)
    pulley = _annulus_x(
        _PULLEY_X, cfg.PULLEY_THICK, cfg.DRIVE_PULLEY_OD / 2.0, _SHAFT_R, shaft_cy, shaft_cz
    )
    hub = _annulus_x(_PULLEY_X - 5.0, 30.0, 17.5, _SHAFT_R, shaft_cy, shaft_cz)
    drive_pulley = shaft.union(pulley).union(hub)

    # Belt: tangent loop between engine pulley and the Ø300 driven pulley
    belt_outer = _belt_loop(
        _PULLEY_X, 13.0,
        cfg.W / 2.0, cfg.CYL_CENTER_Z, cfg.PULLEY_OD / 2.0 + 4.0,
        shaft_cy, shaft_cz, cfg.DRIVE_PULLEY_OD / 2.0 + 4.0,
    )
    belt_inner = _belt_loop(
        _PULLEY_X - 2.0, 17.0,
        cfg.W / 2.0, cfg.CYL_CENTER_Z, cfg.PULLEY_OD / 2.0 - 4.0,
        shaft_cy, shaft_cz, cfg.DRIVE_PULLEY_OD / 2.0 - 4.0,
    )
    belt = belt_outer.cut(belt_inner)

    return {
        "engine_mount": mount.val(),
        "engine_envelope": engine.val(),
        "drive_pulley": drive_pulley.val(),
        "drive_belt": belt.val(),
    }


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    parts = build_engine_drive()
    show(
        *parts.values(),
        names=list(parts.keys()),
        colors=["steelblue", "darkorange", "crimson", "black"],
        reset_camera=Camera.RESET,
    )
