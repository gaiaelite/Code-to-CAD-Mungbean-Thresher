"""Safety guards for rotating parts (main electric-motor assembly).

Owner decisions (2026-12-15): style D mixed — fixed faces are expanded-mesh
lattice panels on a 25 mm border frame (fabrication mesh aperture <=12 mm,
S1; the CAD lattice pitch is nominal at 4x aperture, like the drum mesh),
the outer (+X) belt-service panel is solid plate and removable (bolted,
motor cutout + bolt holes modeled), the feed throat is a G3 parallel-bar
grate with 6 mm clear gap, and the exposed left shaft stub gets a cup guard.

Placement (all derived from cfg / existing envelopes, see config.py GUARD_*):
  - BeltGuard: X1040-1140, Y195-625, Z755-1425 around the 300 mm driven
    pulley (X1060-1085, Y375, Z1250), 75 mm drive pulley (Y435, Z840) and
    V-belt; open on the machine side (-X, clear of the UCF210 bearing),
    skids bolt to the motor baseplate top (Z751).
  - ShaftEndGuard: cup X-155..-62 over the left shaft stub (ends X-125),
    mounting ring at the bearing flange face.
  - FeedThroatGrate: bar grate at FEED_GRATE_Z inside the funnel throat,
    just above the deck cutout (500x500 at deck Z1520).
"""

import math

import cadquery as cq
import config as cfg

FW = cfg.GUARD_FRAME_W
PT = cfg.GUARD_PANEL_THICK
PITCH = cfg.GUARD_MESH_APERTURE * 4.0  # CAD lattice pitch (nominal mesh)
BAR = cfg.GUARD_MESH_BAR


def _box(x0, x1, y0, y1, z0, z1):
    return (
        cq.Workplane("XY")
        .box(x1 - x0, y1 - y0, z1 - z0)
        .translate(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0))
        .val()
    )


def _mesh_panel_xz(x0, x1, y, z0, z1):
    """Mesh lattice panel in the XZ plane at fixed Y (thickness PT in +Y)."""
    solids = [
        _box(x0, x1, y, y + PT, z0, z0 + FW),          # bottom border
        _box(x0, x1, y, y + PT, z1 - FW, z1),          # top border
        _box(x0, x0 + FW, y, y + PT, z0, z1),          # side borders
        _box(x1 - FW, x1, y, y + PT, z0, z1),
    ]
    # Inner vertical bars (along Z), spaced PITCH in X
    x = x0 + FW + PITCH / 2.0
    while x < x1 - FW:
        solids.append(_box(x - BAR / 2.0, x + BAR / 2.0, y, y + PT, z0 + FW, z1 - FW))
        x += PITCH
    # Inner horizontal bars (along X), spaced PITCH in Z
    z = z0 + FW + PITCH / 2.0
    while z < z1 - FW:
        solids.append(_box(x0 + FW, x1 - FW, y, y + PT, z - BAR / 2.0, z + BAR / 2.0))
        z += PITCH
    return solids


def _mesh_panel_xy(x0, x1, y0, y1, z):
    """Mesh lattice panel in the XY plane at fixed Z (thickness PT in +Z)."""
    solids = [
        _box(x0, x1, y0, y0 + FW, z, z + PT),
        _box(x0, x1, y1 - FW, y1, z, z + PT),
        _box(x0, x0 + FW, y0, y1, z, z + PT),
        _box(x1 - FW, x1, y0, y1, z, z + PT),
    ]
    x = x0 + FW + PITCH / 2.0
    while x < x1 - FW:
        solids.append(_box(x - BAR / 2.0, x + BAR / 2.0, y0 + FW, y1 - FW, z, z + PT))
        x += PITCH
    y = y0 + FW + PITCH / 2.0
    while y < y1 - FW:
        solids.append(_box(x0 + FW, x1 - FW, y - BAR / 2.0, y + BAR / 2.0, z, z + PT))
        y += PITCH
    return solids


def _build_belt_guard():
    x0, x1 = cfg.GUARD_BELT_X0, cfg.GUARD_BELT_X1
    y0, y1 = cfg.GUARD_BELT_Y0, cfg.GUARD_BELT_Y1
    z0, z1 = cfg.GUARD_BELT_Z0, cfg.GUARD_BELT_Z1
    solids = []
    # Fixed mesh faces: front (-Y), back (+Y), top (+Z); machine side (-X) open.
    solids += _mesh_panel_xz(x0, x1, y0, z0, z1)
    solids += _mesh_panel_xz(x0, x1, y1 - PT, z0, z1)
    solids += _mesh_panel_xy(x0, x1, y0, y1, z1 - PT)

    # Removable solid service panel on +X face (motor-body cutout + 6x bolt holes).
    panel = cq.Workplane("XY").box(PT, y1 - y0, z1 - z0).translate(
        (x1 - PT / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
    )
    motor_cutout = _box(x1 - PT - 2.0, x1 + 2.0, cfg.MOTOR_CENTER_Y - 95.0,
                        cfg.MOTOR_CENTER_Y + 95.0, cfg.MOTOR_SHAFT_Z - 100.0,
                        cfg.MOTOR_SHAFT_Z + 95.0)
    panel = panel.cut(cq.Workplane(obj=motor_cutout))
    for by, bz in [(y0 + 35.0, z0 + 35.0), (y0 + 35.0, z1 - 35.0),
                   (y1 - 35.0, z0 + 35.0), (y1 - 35.0, z1 - 35.0),
                   (y0 + 35.0, (z0 + z1) / 2.0), (y1 - 35.0, (z0 + z1) / 2.0)]:
        hole = (
            cq.Workplane("YZ")
            .center(by, bz)
            .circle(6.5 / 2.0)
            .extrude(PT + 4.0)
            .translate((x1 - PT - 2.0, 0, 0))
        )
        panel = panel.cut(hole)
    solids.append(panel.val())

    # Mounting skids along Y on the motor baseplate top (Z751 = plate top):
    # inner skid full length; outer skid split around the motor feet.
    plate_top = cfg.MOTOR_PLAT_Z + cfg.ANGLE_LEG / 2.0 + cfg.MOTOR_PLATE_THICK
    solids.append(_box(x0, x0 + FW, y0, y1, plate_top, z0))
    feet_y0, feet_y1 = cfg.MOTOR_CENTER_Y - 95.0, cfg.MOTOR_CENTER_Y + 95.0
    solids.append(_box(x1 - FW, x1, y0, feet_y0, plate_top, z0))
    solids.append(_box(x1 - FW, x1, feet_y1, y1, plate_top, z0))
    return cq.Compound.makeCompound(solids)


def _build_shaft_end_guard():
    cy, cz = cfg.W / 2.0, cfg.CYL_CENTER_Z
    r_out = cfg.GUARD_SHAFT_OD / 2.0
    r_in = r_out - 3.0
    x_end, x_open = cfg.GUARD_SHAFT_END_X, cfg.GUARD_SHAFT_OPEN_X
    # Cup: closed end disc + tube wall (3 mm sheet)
    cap = (
        cq.Workplane("YZ").circle(r_out).extrude(6.0)
        .translate((x_end, cy, cz)).val()
    )
    tube = (
        cq.Workplane("YZ").circle(r_out).circle(r_in).extrude(x_open - (x_end + 6.0))
        .translate((x_end + 6.0, cy, cz)).val()
    )
    # Mounting flange ring at the open end (bolts to bearing flange, 4x holes)
    ring = (
        cq.Workplane("YZ").circle(r_out + 20.0).circle(r_in).extrude(7.0)
        .translate((x_open, cy, cz))
    )
    for i in range(4):
        ang = math.radians(45.0 + 90.0 * i)
        by, bz = cy + 68.0 * math.cos(ang), cz + 68.0 * math.sin(ang)
        hole = (
            cq.Workplane("YZ").center(by, bz).circle(7.0 / 2.0).extrude(11.0)
            .translate((x_open - 2.0, 0, 0))
        )
        ring = ring.cut(hole)
    return cq.Compound.makeCompound([cap, tube, ring.val()])


def _build_feed_throat_grate():
    cx, cy = cfg.L / 2.0, cfg.W / 2.0
    z0 = cfg.FEED_GRATE_Z
    bar_t = 6.0
    # Outer frame sized to the funnel throat at this Z (500 + Z-offset into funnel)
    half = (cfg.FUNNEL_BASE_W + (z0 - cfg.TOP_SURFACE_Z)) / 2.0  # 512.5 at Z1545
    x0, x1, y0, y1 = cx - half, cx + half, cy - half, cy + half
    solids = [
        _box(x0, x1, y0, y0 + FW, z0, z0 + 8.0),
        _box(x0, x1, y1 - FW, y1, z0, z0 + 8.0),
        _box(x0, x0 + FW, y0, y1, z0, z0 + 8.0),
        _box(x1 - FW, x1, y0, y1, z0, z0 + 8.0),
    ]
    # Parallel bars along X with FEED_GRATE_GAP clear gap (G3)
    pitch = cfg.FEED_GRATE_BAR_W + cfg.FEED_GRATE_GAP
    y = y0 + FW + cfg.FEED_GRATE_GAP
    while y + cfg.FEED_GRATE_BAR_W <= y1 - FW - cfg.FEED_GRATE_GAP + 0.01:
        solids.append(_box(x0 + FW, x1 - FW, y, y + cfg.FEED_GRATE_BAR_W, z0, z0 + bar_t))
        y += pitch
    # Cross straps under the bars (tie the grate, clear of the deck below)
    for sx in (cx - 180.0, cx, cx + 180.0):
        solids.append(_box(sx - 7.0, sx + 7.0, y0 + FW, y1 - FW, z0 - 6.0, z0))
    return cq.Compound.makeCompound(solids)


def build_guards():
    return _build_belt_guard(), _build_shaft_end_guard(), _build_feed_throat_grate()


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    belt, shaft, grate = build_guards()
    show(belt, shaft, grate,
         names=["BeltGuard_MainDrive", "ShaftEndGuard_Left", "FeedThroatGrate_G3"],
         colors=["darkorange", "darkorange", "goldenrod"],
         reset_camera=Camera.RESET)
