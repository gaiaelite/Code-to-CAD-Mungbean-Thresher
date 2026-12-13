import cadquery as cq
import config as cfg


def _annulus_x(x_start, length, r_out, r_in):
    return (
        cq.Workplane("YZ")
        .circle(r_out)
        .circle(r_in)
        .extrude(length)
        .translate((x_start, cfg.W / 2.0, cfg.CYL_CENTER_Z))
    )


def _cylinder_x(x_start, length, radius):
    return (
        cq.Workplane("YZ")
        .circle(radius)
        .extrude(length)
        .translate((x_start, cfg.W / 2.0, cfg.CYL_CENTER_Z))
    )


def build_bearings() -> cq.Compound:
    """UCF210 square-flange bearing units (Phase 7 pilot, option C).

    Each unit is an envelope model of a bought UCF210 (UC210 insert in F210
    cast housing): 143x143 flange plate on the end-wall outer face with Ø90
    centre recess and 4x Ø16 bolt holes on a 111 mm square pattern, Ø115
    housing boss, and the Ø90/Ø50 insert tube standing out to the unit's
    total width. Boss/insert modeled diameters overlap by 1-2 mm so the
    three envelope solids fuse into one valid solid per unit; external
    envelope dimensions are the catalogue values in config.py.
    """
    units = []
    for side in (-1, 1):  # outward direction from each end wall (-X left, +X right)
        wall_x = 0.0 if side < 0 else cfg.L

        def interval(d0, d1):
            lo = wall_x + side * d0
            hi = wall_x + side * d1
            return min(lo, hi), abs(d1 - d0)

        # Flange plate against the wall outer face
        flange = (
            cq.Workplane("XY")
            .box(cfg.UCF_FLANGE_THICK, cfg.UCF_FLANGE_SIZE, cfg.UCF_FLANGE_SIZE)
            .translate(
                (wall_x + side * cfg.UCF_FLANGE_THICK / 2.0, cfg.W / 2.0, cfg.CYL_CENTER_Z)
            )
        )
        fx, flen = interval(-2.0, cfg.UCF_FLANGE_THICK + 2.0)
        flange = flange.cut(_cylinder_x(fx, flen, cfg.UCF_INSERT_OD / 2.0))
        half = cfg.UCF_BOLT_SPACING / 2.0
        for dy in (-half, half):
            for dz in (-half, half):
                bx, blen = interval(-2.0, cfg.UCF_FLANGE_THICK + 2.0)
                hole = (
                    cq.Workplane("YZ")
                    .center(dy, dz)
                    .circle(cfg.UCF_BOLT_HOLE_DIA / 2.0)
                    .extrude(blen)
                    .translate((bx, cfg.W / 2.0, cfg.CYL_CENTER_Z))
                )
                flange = flange.cut(hole)

        # Housing boss (Ø115 tube, Ø88 modeled bore for fused-envelope overlap);
        # housing width measures from the flange back (mounting) face, so the
        # insert stands out beyond the boss front to the total width.
        boss_x, boss_len = interval(0.0, cfg.UCF_HOUSING_WIDTH)
        boss = _annulus_x(
            boss_x, boss_len, cfg.UCF_HOUSING_OD / 2.0, cfg.UCF_INSERT_OD / 2.0 - 1.0
        )

        # Insert tube (Ø90/Ø50) standing out to the unit's total width
        ins_x, ins_len = interval(
            cfg.UCF_TOTAL_WIDTH - cfg.UCF_INSERT_WIDTH, cfg.UCF_TOTAL_WIDTH
        )
        insert = _annulus_x(ins_x, ins_len, cfg.UCF_INSERT_OD / 2.0, cfg.SHAFT_R)

        units.append(flange.union(boss).union(insert).val())

    return cq.Compound.makeCompound(units)


if __name__ == "__main__":
    from ocp_vscode import show

    show(build_bearings(), names=["FlangeBearings_UCF210_2x"], colors=["limegreen"])
