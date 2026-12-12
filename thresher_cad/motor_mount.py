import math
import cadquery as cq
import config as cfg

# Angle bar 50 x 50 x 5 mm specifications
ANGLE_LEG = getattr(cfg, "ANGLE_LEG", 50.0)      # 50 mm leg width
ANGLE_THICK = getattr(cfg, "ANGLE_THICK", 5.0)  # 5 mm leg thickness


def _angle_beam(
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
      - axis == "Y": (x_dir, z_dir) e.g. ("+", "+") puts solid legs on +X and +Z faces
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


def _belt_loop(
    x_start: float,
    thick: float,
    y1: float,
    z1: float,
    r1: float,
    y2: float,
    z2: float,
    r2: float,
) -> cq.Workplane:
    """Creates a closed tangent belt loop between two pulleys in the YZ plane."""
    dy = y2 - y1
    dz = z2 - z1
    dist = math.hypot(dy, dz)
    theta = math.atan2(dz, dy)
    alpha = math.asin(max(-0.99, min(0.99, (r1 - r2) / dist)))

    phi1 = theta + (math.pi / 2.0 - alpha)
    phi2 = theta - (math.pi / 2.0 - alpha)

    p1_a = (y1 + r1 * math.cos(phi1), z1 + r1 * math.sin(phi1))
    p1_mid = (y1 + r1 * math.cos(theta + math.pi), z1 + r1 * math.sin(theta + math.pi))
    p1_b = (y1 + r1 * math.cos(phi2), z1 + r1 * math.sin(phi2))

    p2_b = (y2 + r2 * math.cos(phi2), z2 + r2 * math.sin(phi2))
    p2_mid = (y2 + r2 * math.cos(theta), z2 + r2 * math.sin(theta))
    p2_a = (y2 + r2 * math.cos(phi1), z2 + r2 * math.sin(phi1))

    return (
        cq.Workplane("YZ")
        .workplane(offset=x_start)
        .moveTo(*p1_a)
        .threePointArc(p1_mid, p1_b)
        .lineTo(*p2_b)
        .threePointArc(p2_mid, p2_a)
        .close()
        .extrude(thick)
    )


def build_motor_mount():
    plat_len_x = getattr(cfg, "MOTOR_PLAT_X", 340.0)       # Extends X = 1000 to 1340 mm
    plat_wid_y = getattr(cfg, "MOTOR_PLAT_Y", 350.0)       # Spans Y = 260 to 610 mm
    plat_z = getattr(cfg, "MOTOR_PLAT_Z", 720.0)           # Platform beam center Z
    plate_thick = getattr(cfg, "MOTOR_PLATE_THICK", 6.0)
    motor_y = getattr(cfg, "MOTOR_CENTER_Y", 435.0)        # Offset in Y for belt tensioning
    motor_shaft_z = getattr(cfg, "MOTOR_SHAFT_Z", 840.0)
    drive_pulley_od = getattr(cfg, "DRIVE_PULLEY_OD", 75.0)

    y_center = motor_y
    y_arm_1 = y_center - (plat_wid_y / 2.0) + (cfg.T / 2.0)
    y_arm_2 = y_center + (plat_wid_y / 2.0) - (cfg.T / 2.0)

    # Ground vertical rails between bottom frame beam and chute support beam
    rail_z_bot = cfg.T
    rail_z_top = getattr(cfg, "CHUTE_SUPPORT_Z", 995.0)
    rail_h = rail_z_top - rail_z_bot
    brace_low_z = 340.0

    # 1. Structural Cantilever Bracket + Diagonal Knee Braces + Slotted Baseplate (50x50x5 mm Angle Bars)
    parts = []
    for ay, y_dir in [(y_arm_1, "-"), (y_arm_2, "+")]:
        # Vertical mounting rail welded to right frame beams (same centerline)
        v_rail = _angle_beam(ANGLE_LEG, ANGLE_LEG, rail_h, "Z", ("-", y_dir)).translate(
            (cfg.L + cfg.T / 2.0, ay, rail_z_bot + rail_h / 2.0)
        )
        parts.append(v_rail.val())

        # Horizontal cantilever arm (same centerline, top flange "+Z" supports baseplate)
        h_arm = _angle_beam(
            plat_len_x - cfg.T, ANGLE_LEG, ANGLE_LEG, "X", (y_dir, "+")
        ).translate((cfg.L + cfg.T + (plat_len_x - cfg.T) / 2.0, ay, plat_z))
        parts.append(h_arm.val())

        # Diagonal knee brace supporting the cantilever tip (same centerline)
        dx_b = plat_len_x - 30.0
        dz_b = plat_z - brace_low_z - cfg.T
        brace_len = math.hypot(dx_b, dz_b)
        brace_ang = math.degrees(math.atan2(dz_b, dx_b))
        brace = (
            _angle_beam(brace_len, ANGLE_LEG, ANGLE_LEG, "X", (y_dir, "-"))
            .rotate((0, 0, 0), (0, 1, 0), -brace_ang)
            .translate(
                (
                    cfg.L + cfg.T + dx_b / 2.0,
                    ay,
                    brace_low_z + cfg.T / 2.0 + dz_b / 2.0,
                )
            )
        )
        parts.append(brace.val())

    # Outer Y cross-bar tying the two cantilever tips together (same centerline)
    end_tie = _angle_beam(
        ANGLE_LEG, plat_wid_y, ANGLE_LEG, "Y", ("+", "+")
    ).translate((cfg.L + plat_len_x - cfg.T / 2.0, y_center, plat_z))
    parts.append(end_tie.val())

    # Top slotted baseplate seated flush on top of the 50 mm angle-bar flange
    z_plate_bot = plat_z + (ANGLE_LEG / 2.0)
    base_plate = (
        cq.Workplane("XY")
        .box(plat_len_x - cfg.T, plat_wid_y, plate_thick)
        .translate(
            (
                cfg.L + cfg.T + (plat_len_x - cfg.T) / 2.0,
                y_center,
                z_plate_bot + plate_thick / 2.0,
            )
        )
    )

    # Cut 4 oblong belt-tensioning slots along Y
    for sx in [cfg.L + 110.0, cfg.L + 270.0]:
        for sy in [y_center - 85.0, y_center + 85.0]:
            slot = (
                cq.Workplane("XY")
                .slot2D(50.0, 12.0, 90.0)
                .extrude(plate_thick + 4.0)
                .translate((sx, sy, z_plate_bot - 2.0))
            )
            base_plate = base_plate.cut(slot)

    parts.append(base_plate.val())
    motor_bracket = cq.Compound.makeCompound(parts)

    # 2. Motor / Engine Block + 75 mm Drive Pulley (aligned at X = 1057.5 mm)
    pulley_x = cfg.L + 45.0
    pulley_thick = cfg.PULLEY_THICK
    drive_r = drive_pulley_od / 2.0
    motor_shaft_r = 12.0

    drive_pulley = (
        cq.Workplane("YZ")
        .circle(drive_r)
        .circle(motor_shaft_r)
        .extrude(pulley_thick)
        .translate((pulley_x, motor_y, motor_shaft_z))
    )

    groove = (
        cq.Workplane("XZ")
        .workplane(offset=motor_y)
        .moveTo(pulley_x + pulley_thick / 2.0 - 6.0, motor_shaft_z + drive_r + 1.0)
        .lineTo(pulley_x + pulley_thick / 2.0, motor_shaft_z + drive_r - 8.0)
        .lineTo(pulley_x + pulley_thick / 2.0 + 6.0, motor_shaft_z + drive_r + 1.0)
        .close()
        .revolve(360.0, (pulley_x, motor_shaft_z, 0), (pulley_x + 1.0, motor_shaft_z, 0))
    )
    drive_pulley = drive_pulley.cut(groove)

    motor_shaft = (
        cq.Workplane("YZ")
        .circle(motor_shaft_r)
        .extrude(65.0)
        .translate((pulley_x - 5.0, motor_y, motor_shaft_z))
    )
    motor_body = (
        cq.Workplane("YZ")
        .circle(85.0)
        .extrude(220.0)
        .translate((pulley_x + 55.0, motor_y, motor_shaft_z))
    )
    z_plate_top = z_plate_bot + plate_thick
    foot_h = (motor_shaft_z - 75.0) - z_plate_top
    motor_feet = (
        cq.Workplane("XY")
        .box(190.0, 190.0, max(10.0, foot_h))
        .translate((pulley_x + 165.0, motor_y, z_plate_top + max(10.0, foot_h) / 2.0))
    )

    motor_assembly = (
        drive_pulley
        .union(motor_shaft)
        .union(motor_body)
        .union(motor_feet)
    )

    # 3. V-Belt connecting Drive Pulley (75 mm) to Driven Drum Pulley (150 mm)
    belt_x = pulley_x + (pulley_thick / 2.0) - 6.5
    belt_w = 13.0
    driven_r = cfg.PULLEY_OD / 2.0

    belt_outer = _belt_loop(
        belt_x,
        belt_w,
        cfg.W / 2.0,
        cfg.CYL_CENTER_Z,
        driven_r,
        motor_y,
        motor_shaft_z,
        drive_r,
    )
    belt_inner = _belt_loop(
        belt_x - 2.0,
        belt_w + 4.0,
        cfg.W / 2.0,
        cfg.CYL_CENTER_Z,
        driven_r - 8.0,
        motor_y,
        motor_shaft_z,
        drive_r - 8.0,
    )
    v_belt = belt_outer.cut(belt_inner)

    return motor_bracket, motor_assembly, v_belt


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    bracket, motor, belt = build_motor_mount()
    show(
        bracket,
        motor,
        belt,
        names=["MotorMountBracket_Angle50x50x5", "MotorAndDrivePulley_75mm", "VBelt_Drive"],
        colors=["steelblue", "dimgray", "black"],
        reset_camera=Camera.RESET,
    )