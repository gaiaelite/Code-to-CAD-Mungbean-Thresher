import math
import cadquery as cq
import config as cfg
from cq_helpers import rect_bolt_positions


def build_funnel() -> cq.Shape:
    slope_angle = math.atan2((cfg.FUNNEL_TOP_W - cfg.FUNNEL_BASE_W) / 2.0, cfg.FUNNEL_H)
    horiz_offset = cfg.FUNNEL_THICK / math.cos(slope_angle)

    funnel_outer = (
        cq.Workplane("XY")
        .rect(cfg.FUNNEL_BASE_W, cfg.FUNNEL_BASE_W)
        .workplane(offset=cfg.FUNNEL_H)
        .rect(cfg.FUNNEL_TOP_W, cfg.FUNNEL_TOP_W)
        .loft(ruled=True)
    )

    funnel_inner = (
        cq.Workplane("XY")
        .workplane(offset=-2.0)
        .rect(
            cfg.FUNNEL_BASE_W - 2 * horiz_offset - 4.0 * math.tan(slope_angle),
            cfg.FUNNEL_BASE_W - 2 * horiz_offset - 4.0 * math.tan(slope_angle),
        )
        .workplane(offset=cfg.FUNNEL_H + 4.0)
        .rect(
            cfg.FUNNEL_TOP_W - 2 * horiz_offset + 4.0 * math.tan(slope_angle),
            cfg.FUNNEL_TOP_W - 2 * horiz_offset + 4.0 * math.tan(slope_angle),
        )
        .loft(ruled=True)
    )

    funnel = funnel_outer.cut(funnel_inner).translate(
        (cfg.L / 2.0, cfg.W / 2.0, cfg.TOP_SURFACE_Z)
    )

    # Base flange ring bolted to the deck (Phase 7): 600x600 plate, 3 mm,
    # 8x M6 holes on a 544 mm square pattern (matching deck holes).
    flange_outer = cq.Workplane("XY").box(
        cfg.FUNNEL_FLANGE_SIZE, cfg.FUNNEL_FLANGE_SIZE, cfg.FUNNEL_THICK
    ).translate((cfg.L / 2.0, cfg.W / 2.0, cfg.TOP_SURFACE_Z + cfg.FUNNEL_THICK / 2.0))
    flange_inner = cq.Workplane("XY").box(
        cfg.FUNNEL_BASE_W - 2.0 * cfg.FUNNEL_THICK,
        cfg.FUNNEL_BASE_W - 2.0 * cfg.FUNNEL_THICK,
        cfg.FUNNEL_THICK + 2.0,
    ).translate((cfg.L / 2.0, cfg.W / 2.0, cfg.TOP_SURFACE_Z + cfg.FUNNEL_THICK / 2.0))
    funnel = funnel.union(flange_outer.cut(flange_inner))
    for bx, by in rect_bolt_positions(cfg.L / 2.0, cfg.W / 2.0, 544.0, 544.0):
        bolt_hole = (
            cq.Workplane("XY")
            .workplane(offset=cfg.TOP_SURFACE_Z - 2.0)
            .center(bx, by)
            .circle(cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
            .extrude(cfg.FUNNEL_THICK + 4.0)
        )
        funnel = funnel.cut(bolt_hole)
    return funnel.val()


if __name__ == "__main__":
    from ocp_vscode import show
    show(build_funnel(), names=["SquareFunnel"], colors=["coral"])
    