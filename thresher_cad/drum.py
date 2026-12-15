import math
import cadquery as cq
import config as cfg


def build_drum_assembly():
    r_out = cfg.CYL_DIA / 2.0
    r_in = r_out - cfg.CYL_WALL

    cyl_shell = (
        cq.Workplane("YZ")
        .circle(r_out)
        .circle(r_in)
        .extrude(cfg.CYL_LEN)
        .translate((cfg.CYL_START_X, cfg.W / 2.0, cfg.CYL_CENTER_Z))
    )

    # Top square passage
    chute_height = cfg.TOP_SURFACE_Z - cfg.CYL_CENTER_Z
    chute_outer = (
        cq.Workplane("XY")
        .box(cfg.CHUTE_W, cfg.CHUTE_W, chute_height)
        .translate((cfg.L / 2.0, cfg.W / 2.0, cfg.CYL_CENTER_Z + chute_height / 2.0))
    )
    chute_inner = (
        cq.Workplane("XY")
        .box(cfg.CHUTE_W - 2 * cfg.CHUTE_THICK, cfg.CHUTE_W - 2 * cfg.CHUTE_THICK, chute_height + 4.0)
        .translate((cfg.L / 2.0, cfg.W / 2.0, cfg.CYL_CENTER_Z + chute_height / 2.0))
    )
    square_chute = chute_outer.cut(chute_inner)

    drum_bore_plug = (
        cq.Workplane("YZ")
        .circle(r_in)
        .extrude(cfg.CYL_LEN + 20.0)
        .translate((cfg.CYL_START_X - 10.0, cfg.W / 2.0, cfg.CYL_CENTER_Z))
    )
    square_chute_trimmed = square_chute.cut(drum_bore_plug)

    passage_hole_cutter = (
        cq.Workplane("XY")
        .box(cfg.CHUTE_W - 2 * cfg.CHUTE_THICK, cfg.CHUTE_W - 2 * cfg.CHUTE_THICK, chute_height)
        .translate((cfg.L / 2.0, cfg.W / 2.0, cfg.CYL_CENTER_Z + chute_height / 2.0))
    )
    cyl_opened = cyl_shell.cut(passage_hole_cutter)
    drum_body = cyl_opened.union(square_chute_trimmed)

    # Cut 0.5 mm mesh holes around remaining cylinder wall
    num_around = int((math.pi * cfg.CYL_DIA) / cfg.HOLE_PITCH)
    num_along = int((cfg.CYL_LEN - 2 * cfg.HOLE_PITCH) / cfg.HOLE_PITCH) + 1

    punches = []
    for i in range(num_along):
        x_pos = cfg.HOLE_PITCH + i * cfg.HOLE_PITCH
        angle_offset = (180.0 / num_around) if (i % 2 == 1) else 0.0
        for j in range(num_around):
            angle = j * (360.0 / num_around) + angle_offset
            norm_angle = angle % 360.0
            if 35.0 < norm_angle < 145.0:
                continue
            pin = (
                cq.Workplane("XY")
                .workplane(offset=r_in - 1.0)
                .center(x_pos, 0)
                .circle(cfg.HOLE_DIA / 2.0)
                .extrude(cfg.CYL_WALL + 2.0)
                .rotate((0, 0, 0), (1, 0, 0), angle)
            )
            punches.append(pin.val())

    punch_compound = cq.Compound.makeCompound(punches).translate(
        (cfg.CYL_START_X, cfg.W / 2.0, cfg.CYL_CENTER_Z)
    )
    drum_with_passage = drum_body.cut(cq.Workplane(obj=punch_compound))

    # End rings, end covers and rotary shaft seals (Phase 7 pilot bolted joint).
    # Stack from each drum rim outward: shell end face -> welded end ring
    # (END_RING_THICK) -> end cover (COVER_THICK) bolted 8xM8 through both.
    def bolt_hole_cutters(x_start, thick):
        cutters = []
        for i in range(cfg.COVER_BOLT_COUNT):
            ang = math.radians(22.5 + 360.0 * i / cfg.COVER_BOLT_COUNT)
            u = (cfg.COVER_BOLT_PCD / 2.0) * math.cos(ang)
            v = (cfg.COVER_BOLT_PCD / 2.0) * math.sin(ang)
            cutters.append(
                cq.Workplane("YZ")
                .center(u, v)
                .circle(cfg.COVER_BOLT_HOLE_DIA / 2.0)
                .extrude(thick + 4.0)
                .translate((x_start - 2.0, cfg.W / 2.0, cfg.CYL_CENTER_Z))
            )
        return cutters

    ring_x_positions = [
        cfg.CYL_START_X - cfg.END_RING_THICK,
        cfg.CYL_END_X,
    ]
    cover_x_positions = [
        cfg.CYL_START_X - cfg.END_RING_THICK - cfg.COVER_THICK,
        cfg.CYL_END_X + cfg.END_RING_THICK,
    ]

    for rx in ring_x_positions:
        end_ring = (
            cq.Workplane("YZ")
            .circle(cfg.END_RING_OD / 2.0)
            .circle(cfg.END_RING_ID / 2.0)
            .extrude(cfg.END_RING_THICK)
            .translate((rx, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        )
        for cutter in bolt_hole_cutters(rx, cfg.END_RING_THICK):
            end_ring = end_ring.cut(cutter)
        drum_with_passage = drum_with_passage.union(end_ring)

    cover_parts = []
    seal_parts = []

    for i, cx in enumerate(cover_x_positions):
        outer_x = cx if i == 0 else cx + cfg.COVER_THICK
        boss_x = outer_x if i == 0 else outer_x - cfg.COVER_BOSS_LEN

        cover_plate = (
            cq.Workplane("YZ")
            .circle(cfg.END_RING_OD / 2.0)
            .circle(cfg.COVER_BOSS_OD / 2.0)
            .extrude(cfg.COVER_THICK)
            .translate((cx, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        )
        # Welded boss, flush with the outer face; bores are machined after welding.
        cover_boss = (
            cq.Workplane("YZ")
            .circle(cfg.COVER_BOSS_OD / 2.0)
            .circle(cfg.COVER_THROUGH_BORE_DIA / 2.0)
            .extrude(cfg.COVER_BOSS_LEN)
            .translate((boss_x, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        )
        end_cover = cover_plate.union(cover_boss)
        # Seal pocket on the OUTER face: left cover opens toward -X, right +X.
        pocket_x = outer_x if i == 0 else outer_x - cfg.SEAL_WIDTH
        pocket = (
            cq.Workplane("YZ")
            .circle(cfg.COVER_BORE_DIA / 2.0)
            .extrude(cfg.SEAL_WIDTH)
            .translate((pocket_x, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        )
        end_cover = end_cover.cut(pocket)
        for cutter in bolt_hole_cutters(cx, cfg.COVER_THICK):
            end_cover = end_cover.cut(cutter)
        cover_parts.append(end_cover.val())

        rotary_seal = (
            cq.Workplane("YZ")
            .circle(cfg.COVER_BORE_DIA / 2.0)
            .circle(cfg.SHAFT_R + cfg.SEAL_CLEARANCE)
            .extrude(cfg.SEAL_WIDTH)
            .translate((pocket_x, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        )
        seal_parts.append(rotary_seal.val())

    end_covers = cq.Compound.makeCompound(cover_parts)
    shaft_seals = cq.Compound.makeCompound(seal_parts)

    return drum_with_passage.val(), end_covers, shaft_seals


if __name__ == "__main__":
    from ocp_vscode import show
    drum, covers, seals = build_drum_assembly()
    show(drum, covers, seals, colors=["seagreen", "darkslategray", "magenta"])