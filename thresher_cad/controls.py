"""Electrical control enclosure + motor disconnect (envelope model).

Placement (agreed installation layout, machine coords):
  - Main control enclosure on the front-left frame post, door facing -Y
    (operator side), centre (CONTROL_ENC_CX, CONTROL_ENC_CY, CONTROL_ENC_CZ)
    = (300, -95, 1200), size 400x150x300, with mounting straps to the post,
    disconnect lever, E-stop mushroom and bottom cable glands/conduit stubs.
    Houses (physically, not modeled internals) the main isolator, drum-motor
    starter/VFD and blower starter; interlock: blower proven before drum.
  - Local lockable disconnect for the main (drum) motor on the right-front
    post (+X face of X=1000 post), within sight of the motor/belt guard.

This is a bought-unit envelope like the motor/blower models — internals,
ratings and cable sizes are selected at purchase/installation.
"""

import cadquery as cq
import config as cfg


def _box(x0, x1, y0, y1, z0, z1):
    return (
        cq.Workplane("XY")
        .box(x1 - x0, y1 - y0, z1 - z0)
        .translate(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0))
        .val()
    )


def _cyl_y(r, y0, y1, cx, cz):
    return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(cx, y0, cz), cq.Vector(0, 1, 0))


def _cyl_z(r, z0, z1, cx, cy):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1))


def build_controls():
    solids = []
    cx, cy, cz = cfg.CONTROL_ENC_CX, cfg.CONTROL_ENC_CY, cfg.CONTROL_ENC_CZ
    hw, hd, hh = cfg.CONTROL_ENC_W / 2.0, cfg.CONTROL_ENC_D / 2.0, cfg.CONTROL_ENC_H / 2.0
    x0, x1, yb, yf, z0, z1 = cx - hw, cx + hw, cy - hd, cy + hd, cz - hh, cz + hh

    # Mounting straps from enclosure back (Y=yb+2*hd face) to front frame face Y=0
    for sx in (cx - 140.0, cx + 140.0):
        solids.append(_box(sx - 15.0, sx + 15.0, yf, 0.0, cz - 90.0, cz - 60.0))
    # Enclosure body + proud door (front, -Y)
    solids.append(_box(x0, x1, yb, yf, z0, z1))
    solids.append(_box(x0 - 5.0, x1 + 5.0, yb - 8.0, yb, z0 - 5.0, z1 + 5.0))
    # Disconnect lever on door (right side): pivot block + vertical grip
    solids.append(_box(cx + 130.0, cx + 175.0, yb - 25.0, yb - 8.0, cz - 15.0, cz + 15.0))
    solids.append(_box(cx + 145.0, cx + 160.0, yb - 45.0, yb - 25.0, cz - 80.0, cz + 10.0))
    # E-stop (left of door): stem + red mushroom cap (modeled in enclosure colour)
    solids.append(_cyl_y(17.0, yb - 26.0, yb - 8.0, cx - 120.0, cz + 65.0))
    solids.append(_cyl_y(27.0, yb - 36.0, yb - 26.0, cx - 120.0, cz + 65.0))
    # Cable glands / conduit stubs out the bottom
    for gx in (cx - 120.0, cx, cx + 150.0):
        solids.append(_cyl_z(11.0, z0 - 30.0, z0, gx, cy))

    # Local main-motor disconnect on the right-front post (+X face, X=L)
    dx0, dx1 = cfg.L + 5.0, cfg.L + 95.0
    solids.append(_box(cfg.L, dx0, 10.0, 40.0, cz - 100.0, cz - 70.0))  # mount strap
    solids.append(_box(dx0, dx1, -20.0, 70.0, cz - 100.0, cz + 100.0))
    solids.append(_box(dx1, dx1 + 8.0, -25.0, 75.0, cz - 105.0, cz + 105.0))  # lid
    solids.append(_box(dx1 + 8.0, dx1 + 30.0, 10.0, 40.0, cz - 60.0, cz - 20.0))  # handle

    return cq.Compound.makeCompound(solids)


def build_budget_controls():
    """Simplified budget control station: small switch box, rotary switch,
    E-stop, one gland - no separate local motor disconnect."""
    solids = []
    cx, cy, cz = cfg.CONTROL_ENC_CX, cfg.CONTROL_ENC_CY, cfg.CONTROL_ENC_CZ
    w, d, h = 250.0, 150.0, 300.0
    hw, hd, hh = w / 2.0, d / 2.0, h / 2.0
    x0, x1, yb, yf, z0, z1 = cx - hw, cx + hw, cy - hd, cy + hd, cz - hh, cz + hh

    # Mounting straps from the enclosure back to the front frame face Y=0
    for sx in (cx - 90.0, cx + 90.0):
        solids.append(_box(sx - 15.0, sx + 15.0, yf, 0.0, cz - 90.0, cz - 60.0))
    # Body + proud door (front, -Y)
    solids.append(_box(x0, x1, yb, yf, z0, z1))
    solids.append(_box(x0 - 5.0, x1 + 5.0, yb - 8.0, yb, z0 - 5.0, z1 + 5.0))
    # One rotary switch (boss + handle) on the door
    solids.append(_cyl_y(22.5, yb - 33.0, yb - 8.0, cx + 50.0, cz))
    solids.append(_box(cx + 20.0, cx + 80.0, yb - 45.0, yb - 33.0, cz - 10.0, cz + 10.0))
    # E-stop (stem + mushroom)
    solids.append(_cyl_y(17.0, yb - 26.0, yb - 8.0, cx - 60.0, cz + 60.0))
    solids.append(_cyl_y(27.0, yb - 36.0, yb - 26.0, cx - 60.0, cz + 60.0))
    # Single cable gland out the bottom
    solids.append(_cyl_z(11.0, z0 - 30.0, z0, cx, cy))

    return cq.Compound.makeCompound(solids)


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    controls = build_controls()
    show(controls, names=["ControlEnclosureAndDisconnects"],
         colors=["steelblue"], reset_camera=Camera.RESET)
