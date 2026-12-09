import cadquery as cq
import config as cfg


def build_bearings() -> cq.Compound:
    bearing_parts = []

    for pb_x in cfg.PB_X_POSITIONS:
        pb_base = (
            cq.Workplane("XY")
            .box(cfg.PB_BASE_W, cfg.PB_BASE_LEN, cfg.PB_BASE_THICK)
            .translate((pb_x, cfg.W / 2.0, cfg.RESTING_BAR_TOP_Z + cfg.PB_BASE_THICK / 2.0))
        )
        pb_pedestal = (
            cq.Workplane("XY")
            .box(
                cfg.PB_BASE_W * 0.85,
                cfg.PB_HOUSING_OD * 0.9,
                cfg.PB_CENTER_H - cfg.PB_BASE_THICK,
            )
            .translate(
                (
                    pb_x,
                    cfg.W / 2.0,
                    cfg.RESTING_BAR_TOP_Z + cfg.PB_BASE_THICK + (cfg.PB_CENTER_H - cfg.PB_BASE_THICK) / 2.0,
                )
            )
        )
        pb_ring = (
            cq.Workplane("YZ")
            .circle(cfg.PB_HOUSING_OD / 2.0)
            .extrude(cfg.PB_BASE_W * 0.95)
            .translate((pb_x - (cfg.PB_BASE_W * 0.95) / 2.0, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        )
        bore_cutter = (
            cq.Workplane("YZ")
            .circle(cfg.SHAFT_R)
            .extrude(cfg.PB_BASE_W + 10.0)
            .translate((pb_x - (cfg.PB_BASE_W + 10.0) / 2.0, cfg.W / 2.0, cfg.CYL_CENTER_Z))
        )
        pb_unit = pb_base.union(pb_pedestal).union(pb_ring).cut(bore_cutter)
        bearing_parts.append(pb_unit.val())

    return cq.Compound.makeCompound(bearing_parts)


if __name__ == "__main__":
    from ocp_vscode import show
    show(build_bearings(), names=["PillowBlockBearings_2x"], colors=["limegreen"])