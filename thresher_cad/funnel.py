import math
import cadquery as cq
import config as cfg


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

    return funnel_outer.cut(funnel_inner).translate((cfg.L / 2.0, cfg.W / 2.0, cfg.TOP_SURFACE_Z)).val()


if __name__ == "__main__":
    from ocp_vscode import show
    show(build_funnel(), names=["SquareFunnel"], colors=["coral"])
    