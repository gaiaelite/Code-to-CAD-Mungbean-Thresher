import cadquery as cq
import config as cfg


def hollow_beam(dx: float, dy: float, dz: float, axis: str) -> cq.Workplane:
    """Creates a hollow square tube of exact outer size (dx, dy, dz)."""
    outer = cq.Workplane("XY").box(dx, dy, dz)
    if axis == "Z":
        inner = cq.Workplane("XY").box(dx - 2 * cfg.WALL, dy - 2 * cfg.WALL, dz + 2.0)
    elif axis == "X":
        inner = cq.Workplane("XY").box(dx + 2.0, dy - 2 * cfg.WALL, dz - 2 * cfg.WALL)
    else:
        inner = cq.Workplane("XY").box(dx - 2 * cfg.WALL, dy + 2.0, dz - 2 * cfg.WALL)
    return outer.cut(inner)


def build_frame() -> cq.Compound:
    tubes = []

    # 1. Main Frame: 4 Vertical Corner Posts
    for x in [cfg.T / 2, cfg.L - cfg.T / 2]:
        for y in [cfg.T / 2, cfg.W - cfg.T / 2]:
            tubes.append(hollow_beam(cfg.T, cfg.T, cfg.H, "Z").translate((x, y, cfg.H / 2)))

    # Main Frame: Top and Bottom X-Beams
    for z in [cfg.T / 2, cfg.H - cfg.T / 2]:
        for y in [cfg.T / 2, cfg.W - cfg.T / 2]:
            tubes.append(hollow_beam(cfg.L - 2 * cfg.T, cfg.T, cfg.T, "X").translate((cfg.L / 2, y, z)))

    # Main Frame: Top and Bottom Y-Beams
    for z in [cfg.T / 2, cfg.H - cfg.T / 2]:
        for x in [cfg.T / 2, cfg.L - cfg.T / 2]:
            tubes.append(hollow_beam(cfg.T, cfg.W - 2 * cfg.T, cfg.T, "Y").translate((x, cfg.W / 2, z)))

    # 2. Bearing Resting Bars on Both Sides
    for pb_x in cfg.PB_X_POSITIONS:
        tubes.append(
            hollow_beam(cfg.T, cfg.W - 2 * cfg.T, cfg.T, "Y").translate(
                (pb_x, cfg.W / 2.0, cfg.RESTING_BAR_CENTER_Z)
            )
        )
        for y in [cfg.T / 2, cfg.W - cfg.T / 2]:
            tubes.append(
                hollow_beam(cfg.L - 2 * cfg.T, cfg.T, cfg.T, "X").translate(
                    (cfg.L / 2.0, y, cfg.RESTING_BAR_CENTER_Z)
                )
            )

    # 3. Four Horizontal Perimeter Support Bars for Exit Chute at Z = 995 mm
    chute_support_z = getattr(cfg, "CHUTE_SUPPORT_Z", 995.0)
    for y in [cfg.T / 2, cfg.W - cfg.T / 2]:
        tubes.append(
            hollow_beam(cfg.L - 2 * cfg.T, cfg.T, cfg.T, "X").translate(
                (cfg.L / 2.0, y, chute_support_z)
            )
        )
    for x in [cfg.T / 2, cfg.L - cfg.T / 2]:
        tubes.append(
            hollow_beam(cfg.T, cfg.W - 2 * cfg.T, cfg.T, "Y").translate(
                (x, cfg.W / 2.0, chute_support_z)
            )
        )

    # 4. External Back (Y = 750 to 1200 mm) Blower & Cyclone Frame + Vertical Legs
    arm_len = getattr(cfg, "CYCLONE_ARM_LEN", 450.0)
    arm_z_levels = getattr(cfg, "CYCLONE_ARM_Z", [500.0, 1200.0])
    rear_post_y = cfg.W + arm_len - (cfg.T / 2.0)       # 1195.0 mm
    rear_post_h = max(arm_z_levels) + (cfg.T / 2.0)     # 1205.0 mm

    # Two full-height vertical support posts at the outer rear corners (Z = 0 to 1205 mm)
    for x in [cfg.T / 2.0, cfg.L - cfg.T / 2.0]:
        tubes.append(
            hollow_beam(cfg.T, cfg.T, rear_post_h, "Z").translate(
                (x, rear_post_y, rear_post_h / 2.0)
            )
        )

    # Horizontal +Y tie arms and rear X cross-bars at Ground (Z = 5 mm), Z = 500 mm, and Z = 1200 mm
    for az in [cfg.T / 2.0] + list(arm_z_levels):
        for x in [cfg.T / 2.0, cfg.L - cfg.T / 2.0]:
            tubes.append(
                hollow_beam(cfg.T, arm_len - cfg.T, cfg.T, "Y").translate(
                    (x, cfg.W + (arm_len - cfg.T) / 2.0, az)
                )
            )
        tubes.append(
            hollow_beam(cfg.L - 2.0 * cfg.T, cfg.T, cfg.T, "X").translate(
                (cfg.L / 2.0, rear_post_y, az)
            )
        )

    # 5. External Right (X = 1000 to 1340 mm) Motor Mount Vertical Support Legs
    plat_len_x = getattr(cfg, "MOTOR_PLAT_X", 340.0)
    plat_wid_y = getattr(cfg, "MOTOR_PLAT_Y", 350.0)
    plat_z = getattr(cfg, "MOTOR_PLAT_Z", 720.0)
    motor_y = getattr(cfg, "MOTOR_CENTER_Y", 435.0)

    motor_leg_x = cfg.L + plat_len_x - (cfg.T / 2.0)    # 1335.0 mm
    motor_leg_h = plat_z - (cfg.T / 2.0)                # 715.0 mm (meets underside of motor platform)
    y_arm_1 = motor_y - (plat_wid_y / 2.0) + (cfg.T / 2.0)  # 265.0 mm
    y_arm_2 = motor_y + (plat_wid_y / 2.0) - (cfg.T / 2.0)  # 605.0 mm

    for ay in [y_arm_1, y_arm_2]:
        # Vertical leg from floor (Z = 0) up to underside of motor platform (Z = 715 mm)
        tubes.append(
            hollow_beam(cfg.T, cfg.T, motor_leg_h, "Z").translate(
                (motor_leg_x, ay, motor_leg_h / 2.0)
            )
        )
        # Ground-level X tie bar locking motor leg back to main frame (Z = 5 mm)
        tubes.append(
            hollow_beam(plat_len_x - cfg.T, cfg.T, cfg.T, "X").translate(
                (cfg.L + (plat_len_x - cfg.T) / 2.0, ay, cfg.T / 2.0)
            )
        )

    # Ground-level outer Y cross-bar tying both motor legs together (Z = 5 mm)
    tubes.append(
        hollow_beam(cfg.T, plat_wid_y - 2.0 * cfg.T, cfg.T, "Y").translate(
            (motor_leg_x, motor_y, cfg.T / 2.0)
        )
    )

    return cq.Compound.makeCompound([t.val() for t in tubes])


if __name__ == "__main__":
    from ocp_vscode import show, Camera
    show(
        build_frame(),
        names=["SquareTubeFrame_FullSupports"],
        colors=["steelblue"],
        reset_camera=Camera.RESET,
    )