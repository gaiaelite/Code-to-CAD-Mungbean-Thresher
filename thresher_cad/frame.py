import cadquery as cq
import config as cfg

# Angle bar 50 x 50 x 5 mm specifications from config.py (frame members use
# angle bar; cfg.T still applies to member placement offsets)
ANGLE_LEG = cfg.ANGLE_LEG
ANGLE_THICK = cfg.ANGLE_THICK


def angle_beam(
    dx: float,
    dy: float,
    dz: float,
    axis: str,
    flange_dirs: tuple[str, str] = ("-", "+"),
) -> cq.Workplane:
    """Creates an equal-leg angle bar (50x50x5 mm) within exact outer bounds (dx, dy, dz).

    flange_dirs specifies which two faces of the cross-section carry the solid legs:
      - axis == "Z": (x_dir, y_dir) e.g. ("-", "-") puts solid legs on -X and -Y faces
      - axis == "X": (y_dir, z_dir) e.g. ("-", "+") puts solid legs on -Y and +Z faces
      - axis == "Y": (x_dir, z_dir) e.g. ("-", "+") puts solid legs on -X and +Z faces
    """
    t = ANGLE_THICK
    outer = cq.Workplane("XY").box(dx, dy, dz)

    s0 = 1.0 if flange_dirs[0] == "-" else -1.0
    s1 = 1.0 if flange_dirs[1] == "-" else -1.0

    if axis == "Z":
        inner = (
            cq.Workplane("XY")
            .box(dx - t, dy - t, dz + 2.0)
            .translate((s0 * t / 2.0, s1 * t / 2.0, 0.0))
        )
    elif axis == "X":
        inner = (
            cq.Workplane("XY")
            .box(dx + 2.0, dy - t, dz - t)
            .translate((0.0, s0 * t / 2.0, s1 * t / 2.0))
        )
    else:  # axis == "Y"
        inner = (
            cq.Workplane("XY")
            .box(dx - t, dy + 2.0, dz - t)
            .translate((s0 * t / 2.0, 0.0, s1 * t / 2.0))
        )

    return outer.cut(inner)


def build_frame() -> cq.Compound:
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
            bars.append(
                angle_beam(cfg.L - 2.0 * T, T, T, "X", (y_dir, z_dir)).translate(
                    (cfg.L / 2.0, y, z)
                )
            )

    # Main Frame: Top and Bottom Y-Beams
    for z, z_dir in z_levels:
        for x, x_dir in x_posts:
            bars.append(
                angle_beam(T, cfg.W - 2.0 * T, T, "Y", (x_dir, z_dir)).translate(
                    (x, cfg.W / 2.0, z)
                )
            )

    # 2. Bearing Resting Bars on Both Sides (top horizontal flange "+Z" for bearing base)
    if hasattr(cfg, "CYL_CENTER_Z") and hasattr(cfg, "PB_CENTER_H"):
        resting_bar_z = (cfg.CYL_CENTER_Z - cfg.PB_CENTER_H) - (T / 2.0)
    else:
        resting_bar_z = cfg.RESTING_BAR_CENTER_Z

    for pb_x in cfg.PB_X_POSITIONS:
        bars.append(
            angle_beam(T, cfg.W - 2.0 * T, T, "Y", ("-", "+")).translate(
                (pb_x, cfg.W / 2.0, resting_bar_z)
            )
        )
        for y, y_dir in y_posts:
            bars.append(
                angle_beam(cfg.L - 2.0 * T, T, T, "X", (y_dir, "+")).translate(
                    (cfg.L / 2.0, y, resting_bar_z)
                )
            )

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
        # Ground-level X tie bar locking motor leg back to main frame
        bars.append(
            angle_beam(plat_len_x - T, T, T, "X", (y_dir, "-")).translate(
                (cfg.L + (plat_len_x - T) / 2.0, ay, T / 2.0)
            )
        )

    # Ground-level outer Y cross-bar tying both motor legs together
    bars.append(
        angle_beam(T, plat_wid_y - 2.0 * T, T, "Y", ("+", "-")).translate(
            (motor_leg_x, motor_y, T / 2.0)
        )
    )

    return cq.Compound.makeCompound([b.val() for b in bars])


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    show(
        build_frame(),
        names=["AngleBarFrame_50x50x5"],
        colors=["steelblue"],
        reset_camera=Camera.RESET,
    )

if __name__ == "__main__":
    frame = build_frame()
    cq.exporters.export(
        frame,
        r"C:\GAIAPROJECT\gaia-website\Code-to-CAD-Mungbean-Thresher\live_preview.brep",
    )
    print("Exported live_preview.brep")