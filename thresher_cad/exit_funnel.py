import math
import cadquery as cq
import config as cfg


def build_exit_funnel() -> cq.Workplane:
    top_out_x = getattr(cfg, "EXIT_CHUTE_TOP_OUT_X", cfg.L)   # 1000.0 mm
    top_out_y = getattr(cfg, "EXIT_CHUTE_TOP_Y", cfg.W)   # 750.0 mm
    bot_in_x = getattr(cfg, "EXIT_CHUTE_BOT_X", 500.0)        # 500.0 mm
    bot_in_y = getattr(cfg, "EXIT_CHUTE_BOT_Y", 200.0)        # 200.0 mm
    thick = getattr(cfg, "EXIT_CHUTE_THICK", 10.0)            # 10.0 mm
    height = getattr(cfg, "EXIT_CHUTE_H", 400.0)              # 400.0 mm
    baffle_thick = getattr(cfg, "BAFFLE_THICK", 3.0)          # 3.0 mm

    # Solve exact horizontal wall offsets so outer top = 1000x750 and wall thickness = 10 mm
    hx, hy = thick, thick
    for _ in range(10):
        top_in_x = top_out_x - 2.0 * hx
        top_in_y = top_out_y - 2.0 * hy
        slope_x = math.atan2((top_in_x - bot_in_x) / 2.0, height)
        slope_y = math.atan2((top_in_y - bot_in_y) / 2.0, height)
        hx = thick / math.cos(slope_x)
        hy = thick / math.cos(slope_y)

    top_in_x = top_out_x - 2.0 * hx
    top_in_y = top_out_y - 2.0 * hy

    drum_bottom_z = cfg.CYL_CENTER_Z - (cfg.CYL_DIA / 2.0)

    outer_loft = (
        cq.Workplane("XY")
        .rect(bot_in_x + 2.0 * hx, bot_in_y + 2.0 * hy)
        .workplane(offset=height)
        .rect(top_out_x, top_out_y)
        .loft(ruled=True)
    )

    # Extend inner cutter past top and bottom faces for a clean boolean cut
    pad = 2.0
    rate_x = (top_in_x - bot_in_x) / height
    rate_y = (top_in_y - bot_in_y) / height

    inner_cutter = (
        cq.Workplane("XY")
        .workplane(offset=-pad)
        .rect(bot_in_x - pad * rate_x, bot_in_y - pad * rate_y)
        .workplane(offset=height + 2.0 * pad)
        .rect(top_in_x + pad * rate_x, top_in_y + pad * rate_y)
        .loft(ruled=True)
    )

    chute = (
        outer_loft
        .cut(inner_cutter)
        .translate((cfg.L / 2.0, cfg.W / 2.0, drum_bottom_z - height))
    )

    # Exact interior cavity used to trim the angled baffle plates cleanly
    inner_void = (
        cq.Workplane("XY")
        .rect(bot_in_x, bot_in_y)
        .workplane(offset=height)
        .rect(top_in_x, top_in_y)
        .loft(ruled=True)
        .translate((cfg.L / 2.0, cfg.W / 2.0, drum_bottom_z - height))
    )

    # Angled baffle plates: (125 -> 280 mm) on left, (875 -> 720 mm) on right
    baffle_specs = [
        (getattr(cfg, "BAFFLE_LEFT_TOP_X", 125.0), getattr(cfg, "BAFFLE_LEFT_BOT_X", 280.0)),
        (getattr(cfg, "BAFFLE_RIGHT_TOP_X", 875.0), getattr(cfg, "BAFFLE_RIGHT_BOT_X", 720.0)),
    ]

    for top_x, bot_x in baffle_specs:
        b_angle = math.atan2(abs(top_x - bot_x), height)
        b_hx = baffle_thick / math.cos(b_angle)
        b_rate = (top_x - bot_x) / height

        z_bot_ext = drum_bottom_z - height - pad
        z_top_ext = drum_bottom_z + pad
        x_bot_ext = bot_x - pad * b_rate
        x_top_ext = top_x + pad * b_rate

        raw_baffle = (
            cq.Workplane("XY")
            .workplane(offset=z_bot_ext)
            .center(x_bot_ext, cfg.W / 2.0)
            .rect(b_hx, top_out_y)
            .workplane(offset=(z_top_ext - z_bot_ext))
            .center(x_top_ext - x_bot_ext, 0.0)
            .rect(b_hx, top_out_y)
            .loft(ruled=True)
        )
        trimmed_baffle = raw_baffle.intersect(inner_void)
        chute = chute.union(trimmed_baffle)

    # Notch the 4 corners so the chute fits around the 4 vertical frame legs
    for cx in [cfg.T / 2.0, cfg.L - cfg.T / 2.0]:
        for cy in [cfg.T / 2.0, cfg.W - cfg.T / 2.0]:
            leg_notch = (
                cq.Workplane("XY")
                .box(cfg.T, cfg.T, height + 4.0)
                .translate((cx, cy, drum_bottom_z - height / 2.0))
            )
            chute = chute.cut(leg_notch)

    return chute


if __name__ == "__main__":
    from ocp_vscode import show, Camera
    show(
        build_exit_funnel(),
        names=["TaperedExitChute_AngledBaffles"],
        colors=["darkorange"],
        reset_camera=Camera.RESET,
    )