import cadquery as cq
import config as cfg
from cq_helpers import rect_flange_bolt_positions


def build_external_walls() -> cq.Shape:
    thick = cfg.WALL_PANEL_THICK
    bore_dia = cfg.WALL_SHAFT_BORE_DIA  # 55.0 mm

    z_bottom = cfg.CYL_CENTER_Z - (cfg.CYL_DIA / 2.0)  # 1000.0 mm (top of exit chute)
    z_top = cfg.H                                      # 1500.0 mm (underside of top surface)
    wall_h = z_top - z_bottom                          # 500.0 mm
    center_z = z_bottom + (wall_h / 2.0)               # 1250.0 mm

    # 10 mm thick perimeter walls flush with the 1000 x 750 mm frame
    outer_box = cq.Workplane("XY").box(cfg.L, cfg.W, wall_h)
    inner_cut = cq.Workplane("XY").box(
        cfg.L - 2.0 * thick,
        cfg.W - 2.0 * thick,
        wall_h + 4.0,
    )
    walls = outer_box.cut(inner_cut).translate((cfg.L / 2.0, cfg.W / 2.0, center_z))

    # Bearing reinforcement plates welded to the inner faces of both end walls:
    # the UCF210 flange bearings (bearings.py) bolt through wall + this plate.
    for plate_x in (
        thick + cfg.BEARING_PLATE_THICK / 2.0,
        cfg.L - thick - cfg.BEARING_PLATE_THICK / 2.0,
    ):
        plate = cq.Workplane("XY").box(
            cfg.BEARING_PLATE_THICK, cfg.BEARING_PLATE_SIZE, cfg.BEARING_PLATE_SIZE
        ).translate((plate_x, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        walls = walls.union(plate)

    # Cut shaft pass-through holes on left and right walls so the 50 mm shaft can spin freely
    shaft_bore = (
        cq.Workplane("YZ")
        .circle(bore_dia / 2.0)
        .extrude(cfg.L + 20.0)
        .translate((-10.0, cfg.W / 2.0, cfg.CYL_CENTER_Z))
    )
    walls = walls.cut(shaft_bore)

    # Notch out the 4 vertical corner posts so walls do not overlap frame steel
    for cx in [cfg.T / 2.0, cfg.L - cfg.T / 2.0]:
        for cy in [cfg.T / 2.0, cfg.W - cfg.T / 2.0]:
            post_cut = (
                cq.Workplane("XY")
                .box(cfg.T, cfg.T, wall_h + 4.0)
                .translate((cx, cy, center_z))
            )
            walls = walls.cut(post_cut)

    # Notch out the top horizontal frame perimeter bars (Z = 1490 to 1500 mm)
    top_bar_outer = cq.Workplane("XY").box(cfg.L + 2.0, cfg.W + 2.0, cfg.T)
    top_bar_inner = cq.Workplane("XY").box(
        cfg.L - 2.0 * cfg.T,
        cfg.W - 2.0 * cfg.T,
        cfg.T + 2.0,
    )
    top_bar_cut = top_bar_outer.cut(top_bar_inner).translate(
        (cfg.L / 2.0, cfg.W / 2.0, cfg.H - cfg.T / 2.0)
    )
    walls = walls.cut(top_bar_cut)

    # Bottom/top inward flange rings (Phase 7: 3 mm sheet stiffeners; the bottom
    # ring stacks on the exit chute's top rim flange at Z=1000, the top ring
    # meets the deck underside at Z=1500)
    for ring_z in (z_bottom, z_top - thick):
        ring_outer = cq.Workplane("XY").box(cfg.L, cfg.W, thick).translate(
            (cfg.L / 2.0, cfg.W / 2.0, ring_z + thick / 2.0)
        )
        ring_inner = cq.Workplane("XY").box(
            cfg.L - 2.0 * cfg.SHEET_FLANGE_WIDTH,
            cfg.W - 2.0 * cfg.SHEET_FLANGE_WIDTH,
            thick + 2.0,
        ).translate((cfg.L / 2.0, cfg.W / 2.0, ring_z + thick / 2.0))
        walls = walls.union(ring_outer.cut(ring_inner))
        # M6 bolt holes through this flange ring (matching exit rim / deck holes)
        for bx, by in rect_flange_bolt_positions():
            bolt_hole = (
                cq.Workplane("XY")
                .workplane(offset=ring_z - 2.0)
                .center(bx, by)
                .circle(cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
                .extrude(thick + 4.0)
            )
            walls = walls.cut(bolt_hole)

    # Cut the 4x Ø16 UCF210 flange-bolt holes per end wall (through wall + plate,
    # square pattern 111 mm centred on the shaft). The shaft bore above (Ø55)
    # already passes through the reinforcement plates.
    half_spacing = cfg.UCF_BOLT_SPACING / 2.0
    stack_thick = thick + cfg.BEARING_PLATE_THICK
    for x_start in (-4.0, cfg.L - stack_thick - 4.0):
        for dy in (-half_spacing, half_spacing):
            for dz in (-half_spacing, half_spacing):
                bolt_hole = (
                    cq.Workplane("YZ")
                    .center(dy, dz)
                    .circle(cfg.UCF_BOLT_HOLE_DIA / 2.0)
                    .extrude(stack_thick + 8.0)
                    .translate((x_start, cfg.W / 2.0, cfg.CYL_CENTER_Z))
                )
                walls = walls.cut(bolt_hole)

    return walls.val()


if __name__ == "__main__":
    from ocp_vscode import show, Camera
    show(
        build_external_walls(),
        names=["ExternalWalls_10mm"],
        colors=["slategray"],
        reset_camera=Camera.RESET,
    )