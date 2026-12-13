"""Shared CadQuery helpers (Phase 6).

Single implementations of:
  - to_shape / to_shapes: normalise builder returns (cq.Workplane, cq.Shape,
    or tuples thereof) to plain cq.Shape objects;
  - angle_beam: equal-leg angle-bar solids (50x50x5 mm from config.py),
    formerly duplicated as frame.angle_beam and motor_mount._angle_beam.
"""

import math

import cadquery as cq
import config as cfg


def to_shape(obj) -> cq.Shape:
    return obj.val() if isinstance(obj, cq.Workplane) else obj


def to_shapes(result) -> list:
    if isinstance(result, dict):
        return [to_shape(o) for o in result.values()]
    if isinstance(result, tuple):
        return [to_shape(o) for o in result]
    return [to_shape(result)]


def rect_flange_bolt_positions():
    """Bolt-hole centres (global X/Y) for the 1000x750 sheet flange rings.

    26 holes: 8 per long edge (front/back rows inset 15 mm from the outer
    faces, first/last 62.5 mm from the ends, 125 mm pitch) and 5 per short
    edge. The pattern clears the frame corner posts (50x50 at the corners)
    and the Z=995 chute-support angle legs.
    """
    inset = cfg.SHEET_FLANGE_WIDTH / 2.0
    xs = [62.5 + 125.0 * i for i in range(8)]
    ys_side = [cfg.W / 2.0 - 235.0 + 117.5 * i for i in range(5)]
    points = [(x, inset) for x in xs] + [(x, cfg.W - inset) for x in xs]
    points += [(inset, y) for y in ys_side] + [(cfg.L - inset, y) for y in ys_side]
    return points


def rect_bolt_positions(cx, cy, dx, dy):
    """8 bolt-hole centres for a rectangular flange: 4 corners + 4 edge midpoints
    of the rectangle centred at (cx, cy) with bolt-pattern size dx x dy."""
    hx, hy = dx / 2.0, dy / 2.0
    return [
        (cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy),
        (cx - hx, cy), (cx + hx, cy), (cx, cy - hy), (cx, cy + hy),
    ]


def screen_mesh_holes():
    """Centred (x, y) positions of the winnowing-screen perforations.

    Shared by winnowing_screen.py (3D punches) and export_dxf.py (mesh DXF)
    so the flat pattern cannot drift from the modeled panel.
    """
    mesh_w = cfg.SCREEN_PANEL_W - 2.0 * cfg.SCREEN_FRAME_W
    mesh_l = cfg.SCREEN_SLOPE_LEN - 2.0 * cfg.SCREEN_FRAME_W
    pitch = cfg.SCREEN_HOLE_PITCH
    row_dy = pitch * math.sin(math.radians(60.0))
    # Centred, symmetric pattern; every hole circle stays >=2 mm inside the
    # mesh edges (the original corner-origin loop let the top row break out).
    edge_margin = 2.0
    max_y = mesh_l / 2.0 - cfg.SCREEN_HOLE_DIA / 2.0 - edge_margin
    max_x = mesh_w / 2.0 - cfg.SCREEN_HOLE_DIA / 2.0 - edge_margin
    n_rows = int(2 * max_y / row_dy) + 1
    points = []
    for row in range(n_rows):
        y = (row - (n_rows - 1) / 2.0) * row_dy
        x_offset = (pitch / 2.0) if row % 2 else 0.0
        n_cols = int(2 * max_x / pitch) + 1
        for col in range(n_cols):
            x = (col - (n_cols - 1) / 2.0) * pitch + x_offset
            if abs(x) <= max_x:
                points.append((x, y))
    return points


def exit_chute_offsets():
    """Iterative wall-offset solution from exit_funnel.py (shared with DXF).

    Returns (hx, hy, top_in_x, top_in_y): horizontal wall offsets and the
    inner top opening dimensions of the tapered exit chute.
    """
    thick = cfg.EXIT_CHUTE_THICK
    top_out_x, top_out_y = cfg.EXIT_CHUTE_TOP_OUT_X, cfg.EXIT_CHUTE_TOP_OUT_Y
    bot_in_x, bot_in_y = cfg.EXIT_CHUTE_BOT_X, cfg.EXIT_CHUTE_BOT_Y
    height = cfg.EXIT_CHUTE_H
    hx, hy = thick, thick
    for _ in range(10):
        top_in_x = top_out_x - 2.0 * hx
        top_in_y = top_out_y - 2.0 * hy
        slope_x = math.atan2((top_in_x - bot_in_x) / 2.0, height)
        slope_y = math.atan2((top_in_y - bot_in_y) / 2.0, height)
        hx = thick / math.cos(slope_x)
        hy = thick / math.cos(slope_y)
    return hx, hy, top_out_x - 2.0 * hx, top_out_y - 2.0 * hy


def angle_beam(
    dx: float,
    dy: float,
    dz: float,
    axis: str,
    flange_dirs: tuple[str, str] = ("-", "+"),
) -> cq.Workplane:
    """Creates an equal-leg angle bar (50x50x5 mm) within exact outer bounds (dx, dy, dz).

    flange_dirs specifies which two faces of the cross-section carry the solid legs:
      - axis == "Z": (x_dir, y_dir) e.g. ("-", "-") puts solid legs on -X and -Y faces
      - axis == "X": (y_dir, z_dir) e.g. ("-", "+") puts solid legs on -Y and +Z faces
      - axis == "Y": (x_dir, z_dir) e.g. ("-", "+") puts solid legs on -X and +Z faces
                     (or ("+", "+") for +X and +Z faces)
    """
    t = cfg.ANGLE_THICK
    outer = cq.Workplane("XY").box(dx, dy, dz)

    s0 = 1.0 if flange_dirs[0] == "-" else -1.0
    s1 = 1.0 if flange_dirs[1] == "-" else -1.0

    if axis == "Z":
        inner = (
            cq.Workplane("XY")
            .box(dx - t, dy - t, dz + 2.0)
            .translate((s0 * t / 2.0, s1 * t / 2.0, 0.0))
        )
    elif axis == "X":
        inner = (
            cq.Workplane("XY")
            .box(dx + 2.0, dy - t, dz - t)
            .translate((0.0, s0 * t / 2.0, s1 * t / 2.0))
        )
    else:  # axis == "Y"
        inner = (
            cq.Workplane("XY")
            .box(dx - t, dy + 2.0, dz - t)
            .translate((s0 * t / 2.0, 0.0, s1 * t / 2.0))
        )

    return outer.cut(inner)
