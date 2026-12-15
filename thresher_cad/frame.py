import cadquery as cq
import config as cfg
from cq_helpers import angle_beam

# Angle bar 50 x 50 x 5 mm specifications from config.py (frame members use
# angle bar; cfg.T still applies to member placement offsets)
ANGLE_LEG = cfg.ANGLE_LEG


def build_frame(include_motor_mount: bool = True, include_blower_supports: bool = True,
                include_rear_supports: bool = True) -> cq.Compound:
    T = ANGLE_LEG
    bars = []

    # 1. Main Frame: 4 Vertical Corner Posts (outer flanges aligned to frame perimeter)
    x_posts = [(T / 2.0, "-"), (cfg.L - T / 2.0, "+")]
    y_posts = [(T / 2.0, "-"), (cfg.W - T / 2.0, "+")]
    for x, x_dir in x_posts:
        for y, y_dir in y_posts:
            bars.append(
                angle_beam(T, T, cfg.H, "Z", (x_dir, y_dir)).translate((x, y, cfg.H / 2.0))
            )

    # Main Frame: Top and Bottom X-Beams
    z_levels = [(T / 2.0, "-"), (cfg.H - T / 2.0, "+")]
    for z, z_dir in z_levels:
        for y, y_dir in y_posts:
            beam = angle_beam(cfg.L - 2.0 * T, T, T, "X", (y_dir, z_dir)).translate(
                (cfg.L / 2.0, y, z)
            )
            if z_dir == "-":
                # Carriage saddle-bolt holes (Ø13) through the bottom beams'
                # top legs at the bearer-rail crossings (Phase 7 carriage)
                for bx in cfg.CARRIAGE_SADDLE_XS:
                    saddle_hole = (
                        cq.Workplane("XY")
                        .workplane(offset=-2.0)
                        .center(bx, y)
                        .circle(6.5)
                        .extrude(T + 4.0)
                    )
                    beam = beam.cut(saddle_hole)
            bars.append(beam)

    # Main Frame: Top and Bottom Y-Beams
    for z, z_dir in z_levels:
        for x, x_dir in x_posts:
            bars.append(
                angle_beam(T, cfg.W - 2.0 * T, T, "Y", (x_dir, z_dir)).translate(
                    (x, cfg.W / 2.0, z)
                )
            )

    # 2. (Bearing resting bars removed in Phase 7 pilot: UCF210 flange bearings
    # mount directly on reinforced end walls - see bearings.py/external_walls.py.)

    # 3. Four Horizontal Perimeter Support Bars for Exit Chute at Z = 995 mm
    chute_support_z = cfg.CHUTE_SUPPORT_Z
    for y, y_dir in y_posts:
        bars.append(
            angle_beam(cfg.L - 2.0 * T, T, T, "X", (y_dir, "+")).translate(
                (cfg.L / 2.0, y, chute_support_z)
            )
        )
    for x, x_dir in x_posts:
        bars.append(
            angle_beam(T, cfg.W - 2.0 * T, T, "Y", (x_dir, "+")).translate(
                (x, cfg.W / 2.0, chute_support_z)
            )
        )

    # 4. External Back (Y = 750 to 1200 mm) Blower & Cyclone Frame + Vertical Legs
    arm_len = cfg.CYCLONE_ARM_LEN
    arm_z_levels = cfg.CYCLONE_ARM_Z
    rear_post_y = cfg.W + arm_len - (T / 2.0)
    rear_post_h = max(arm_z_levels) + (T / 2.0)

    if include_rear_supports:
        # Two full-height vertical support posts at the outer rear corners
        for x, x_dir in x_posts:
            bars.append(
                angle_beam(T, T, rear_post_h, "Z", (x_dir, "+")).translate(
                    (x, rear_post_y, rear_post_h / 2.0)
                )
            )

        # Horizontal +Y tie arms and rear X cross-bars at Ground, Z = 500 mm, and Z = 1200 mm
        rear_z_levels = [(T / 2.0, "-")] + [(az, "+") for az in arm_z_levels]
        for az, z_dir in rear_z_levels:
            for x, x_dir in x_posts:
                bars.append(
                    angle_beam(T, arm_len - T, T, "Y", (x_dir, z_dir)).translate(
                        (x, cfg.W + (arm_len - T) / 2.0, az)
                    )
                )
            bars.append(
                angle_beam(cfg.L - 2.0 * T, T, T, "X", ("+", z_dir)).translate(
                    (cfg.L / 2.0, rear_post_y, az)
                )
            )

    # 5. External Right (X = 1000 to 1340 mm) Motor Mount Vertical Support Legs
    # (skipped for the archived pedal/engine prototype assemblies in
    # prototypes/phase2_variants/ - motor-only protrusion)
    if include_motor_mount:
        # 5. External Right (X = 1000 to 1340 mm) Motor Mount Vertical Support Legs
        plat_len_x = cfg.MOTOR_PLAT_X
        plat_wid_y = cfg.MOTOR_PLAT_Y
        plat_z = cfg.MOTOR_PLAT_Z
        motor_y = cfg.MOTOR_CENTER_Y

        motor_leg_x = cfg.L + plat_len_x - (T / 2.0)
        motor_leg_h = plat_z - (T / 2.0)
        y_arm_1 = motor_y - (plat_wid_y / 2.0) + (T / 2.0)
        y_arm_2 = motor_y + (plat_wid_y / 2.0) - (T / 2.0)

        for ay, y_dir in [(y_arm_1, "-"), (y_arm_2, "+")]:
            # Vertical leg from floor (Z = 0) up to underside of motor platform
            bars.append(
                angle_beam(T, T, motor_leg_h, "Z", ("+", y_dir)).translate(
                    (motor_leg_x, ay, motor_leg_h / 2.0)
                )
            )
            # X tie bar locking motor leg back to main frame (raised to Z=300 so
            # the Phase 7 carriage wheel clears it in transport position)
            bars.append(
                angle_beam(plat_len_x - T, T, T, "X", (y_dir, "-")).translate(
                    (cfg.L + (plat_len_x - T) / 2.0, ay, 300.0)
                )
            )

        # Ground-level outer Y cross-bar tying both motor legs together
        bars.append(
            angle_beam(T, plat_wid_y - 2.0 * T, T, "Y", ("+", "-")).translate(
                (motor_leg_x, motor_y, T / 2.0)
            )
        )

    # 6. Blower support rails under the blower base plate (Phase 7), welded to
    # the rear Z=1200 crossbar; top leg at Z=1200-1205 carries the base plate.
    if include_blower_supports:
        for rail_x in cfg.BLOWER_RAIL_XS:
            rail = angle_beam(T, rear_post_y - 770.0, T, "Y", ("-", "-")).translate(
                (rail_x, 770.0 + (rear_post_y - 770.0) / 2.0, 1180.0)
            )
            for by in cfg.BLOWER_MOUNT_YS:
                rail_hole = (
                    cq.Workplane("XY")
                    .workplane(offset=1198.0)
                    .center(rail_x, by)
                    .circle(cfg.COVER_BOLT_HOLE_DIA / 2.0)
                    .extrude(14.0)
                )
                rail = rail.cut(rail_hole)
            bars.append(rail)

    return cq.Compound.makeCompound([b.val() for b in bars])


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    show(
        build_frame(),
        names=["AngleBarFrame_WithBrackets"],
        colors=["steelblue"],
        reset_camera=Camera.RESET,
    )