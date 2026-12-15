import cadquery as cq
import config as cfg


def build_shaft_assembly():
    shaft_start_x = (cfg.L - cfg.SHAFT_LEN) / 2.0
    shaft_parts = []

    main_shaft = (
        cq.Workplane("YZ")
        .circle(cfg.SHAFT_R)
        .extrude(cfg.SHAFT_LEN)
        .translate((shaft_start_x, cfg.W / 2.0, cfg.CYL_CENTER_Z))
    )
    shaft_parts.append(main_shaft.val())

    num_spikes = int((cfg.CYL_LEN - 2 * cfg.SPIKE_MARGIN) / cfg.SPIKE_SPACING) + 1
    embed_depth = 5.0

    for row in range(cfg.SPIKE_ROWS):
        angle_deg = row * (360.0 / cfg.SPIKE_ROWS)
        stagger = (cfg.SPIKE_SPACING / 2.0) if (row % 2 == 1) else 0.0
        for i in range(num_spikes):
            local_x = cfg.SPIKE_MARGIN + (i * cfg.SPIKE_SPACING) + stagger
            if local_x <= (cfg.CYL_LEN - cfg.SPIKE_MARGIN):
                spike = (
                    cq.Workplane("XY")
                    .workplane(offset=cfg.SHAFT_R - embed_depth)
                    .center(local_x, 0)
                    .circle(cfg.SPIKE_DIA / 2.0)
                    .extrude(cfg.SPIKE_LEN + embed_depth)
                    .rotate((0, 0, 0), (1, 0, 0), angle_deg)
                    .translate((cfg.CYL_START_X, cfg.W / 2.0, cfg.CYL_CENTER_Z))
                )
                shaft_parts.append(spike.val())

    spiked_shaft = cq.Compound.makeCompound(shaft_parts)

    # Outside pulley (starts clear of the right UCF210 bearing, which ends
    # at X = L + UCF_TOTAL_WIDTH = 1054.6; belt plane follows in motor_mount)
    pulley_x = cfg.L + 60.0
    pulley = (
        cq.Workplane("YZ")
        .circle(cfg.PULLEY_OD / 2.0)
        .circle(cfg.SHAFT_R)
        .extrude(cfg.PULLEY_THICK)
        .translate((pulley_x, cfg.W / 2.0, cfg.CYL_CENTER_Z))
    )

    groove_profile = (
        cq.Workplane("XZ")
        .workplane(offset=-cfg.W / 2.0)  # XZ normal is -Y: offset -W/2 puts the profile at Y=+W/2
        .moveTo(pulley_x + cfg.PULLEY_THICK / 2.0 - cfg.V_BELT_WIDTH / 2.0, cfg.CYL_CENTER_Z + cfg.PULLEY_OD / 2.0 + 1.0)
        .lineTo(pulley_x + cfg.PULLEY_THICK / 2.0, cfg.CYL_CENTER_Z + cfg.PULLEY_OD / 2.0 - cfg.V_BELT_DEPTH)
        .lineTo(pulley_x + cfg.PULLEY_THICK / 2.0 + cfg.V_BELT_WIDTH / 2.0, cfg.CYL_CENTER_Z + cfg.PULLEY_OD / 2.0 + 1.0)
        .close()
        .revolve(360.0, (pulley_x, cfg.CYL_CENTER_Z, 0), (pulley_x + 1.0, cfg.CYL_CENTER_Z, 0))
    )
    pulley = pulley.cut(groove_profile)

    # Keyway for 14x9 keystock (hub side, 3.8 deep)
    keyway = (
        cq.Workplane("XY")
        .box(cfg.PULLEY_THICK, 14.0, 10.0)
        .translate((pulley_x + cfg.PULLEY_THICK / 2.0, cfg.W / 2.0,
                    cfg.CYL_CENTER_Z + cfg.SHAFT_R + 5.0 - 3.8))
    )
    pulley = pulley.cut(keyway)

    return spiked_shaft, pulley.val()


if __name__ == "__main__":
    from ocp_vscode import show
    shaft, pulley = build_shaft_assembly()
    show(shaft, pulley, colors=["goldenrod", "crimson"])