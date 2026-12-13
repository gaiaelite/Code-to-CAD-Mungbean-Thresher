import math

import cadquery as cq
import config as cfg


def build_cyclone_blower():
    duct_od = cfg.BLOWER_DUCT_OD
    wall = cfg.CYCLONE_WALL_THICK
    cyc_od = cfg.CYCLONE_OD
    cyc_cyl_h = cfg.CYCLONE_CYL_H
    cyc_cone_h = cfg.CYCLONE_CONE_H
    spout_od = cfg.CYCLONE_SPOUT_OD
    spout_h = cfg.CYCLONE_SPOUT_H

    arm_len = cfg.CYCLONE_ARM_LEN
    arm_z_levels = cfg.CYCLONE_ARM_Z
    z_low_arm = arm_z_levels[0]   # 500.0 mm
    z_high_arm = arm_z_levels[1]  # 1200.0 mm

    duct_r_out = duct_od / 2.0
    duct_r_in = duct_r_out - wall
    cyc_r_out = cyc_od / 2.0
    cyc_r_in = cyc_r_out - wall
    spout_r_out = spout_od / 2.0
    spout_r_in = spout_r_out - wall

    # Center cyclone inside the rear bracket cradle (Y = 750 to 1190 mm -> center Y = 970 mm)
    # Offset X by +100 mm (X = 600 mm) so the X = 500 mm duct enters tangentially with zero bends
    cyc_x = (cfg.L / 2.0) + (cyc_r_out - duct_r_out)  # 600.0 mm
    cyc_y = cfg.W + (arm_len - cfg.T) / 2.0           # 970.0 mm

    # Vertical cyclone coordinates aligned with Z = 500 mm inlet
    z_inlet = z_low_arm                               # 500.0 mm
    z_cyl_bot = z_inlet - 120.0                       # 380.0 mm
    z_cyl_top = z_cyl_bot + cyc_cyl_h                 # 660.0 mm
    z_cone_bot = z_cyl_bot - cyc_cone_h               # 120.0 mm
    z_spout_bot = z_cone_bot - spout_h                # 70.0 mm

    # 1. Upper Cyclone Cylinder
    cyc_cyl = (
        cq.Workplane("XY")
        .workplane(offset=z_cyl_bot)
        .center(cyc_x, cyc_y)
        .circle(cyc_r_out)
        .circle(cyc_r_in)
        .extrude(cyc_cyl_h)
    )

    # Top cover plate with 200 mm vortex finder hole
    cyc_lid = (
        cq.Workplane("XY")
        .workplane(offset=z_cyl_top - wall)
        .center(cyc_x, cyc_y)
        .circle(cyc_r_out)
        .circle(duct_r_out)
        .extrude(wall)
    )

    # 2. Lower Cyclone Cone
    cone_outer = (
        cq.Workplane("XY")
        .workplane(offset=z_cone_bot)
        .center(cyc_x, cyc_y)
        .circle(spout_r_out)
        .workplane(offset=cyc_cone_h)
        .circle(cyc_r_out)
        .loft(ruled=True)
    )
    cone_inner = (
        cq.Workplane("XY")
        .workplane(offset=z_cone_bot - 2.0)
        .center(cyc_x, cyc_y)
        .circle(spout_r_in)
        .workplane(offset=cyc_cone_h + 4.0)
        .circle(cyc_r_in)
        .loft(ruled=True)
    )
    cyc_cone = cone_outer.cut(cone_inner)

    # 3. Bottom Dust Discharge Spout
    cyc_spout = (
        cq.Workplane("XY")
        .workplane(offset=z_spout_bot)
        .center(cyc_x, cyc_y)
        .circle(spout_r_out)
        .circle(spout_r_in)
        .extrude(spout_h)
    )

    # 4. Straight 200 mm Tangential Inlet Duct from Aspirator Collar (Y = 608 to 970 mm)
    y_collar_end = (
        (cfg.W / 2.0)
        + (cfg.ASPIRATOR_Y / 2.0)
        + cfg.ASPIRATOR_THICK
        + 70.0
        + cfg.BLOWER_COLLAR_LEN
    )  # 608.0 mm
    duct_len = cyc_y - y_collar_end

    inlet_plane = cq.Plane(
        origin=(cfg.L / 2.0, y_collar_end, z_inlet),
        xDir=(-1, 0, 0),
        normal=(0, 1, 0),
    )
    inlet_duct = (
        cq.Workplane(inlet_plane)
        .circle(duct_r_out)
        .circle(duct_r_in)
        .extrude(duct_len)
    )
    inlet_bore_cutter = (
        cq.Workplane(inlet_plane)
        .workplane(offset=-2.0)
        .circle(duct_r_in)
        .extrude(duct_len + 10.0)
    )

    # 5. Vortex Finder (Clean Air Riser Pipe from inside cyclone up to Z = 1205 mm)
    z_vortex_bot = z_inlet - 20.0                     # 480.0 mm (dips below inlet)
    z_upper_plate_top = z_high_arm + (cfg.T / 2.0)    # 1205.0 mm
    vortex_pipe = (
        cq.Workplane("XY")
        .workplane(offset=z_vortex_bot)
        .center(cyc_x, cyc_y)
        .circle(duct_r_out)
        .circle(duct_r_in)
        .extrude(z_upper_plate_top - z_vortex_bot)
    )
    vortex_bore_cutter = (
        cq.Workplane("XY")
        .workplane(offset=z_vortex_bot - 2.0)
        .center(cyc_x, cyc_y)
        .circle(duct_r_in)
        .extrude(z_upper_plate_top - z_vortex_bot + 10.0)
    )

    # Vortex-pipe top flange ring (Phase 7): bolted to the blower base plate
    # with 6x M8 on PCD230. Bore matches the pipe inner diameter.
    flange_pts = [
        (
            cyc_x + (cfg.BLOWER_FLANGE_PCD / 2.0) * math.cos(math.radians(60.0 * i)),
            cyc_y + (cfg.BLOWER_FLANGE_PCD / 2.0) * math.sin(math.radians(60.0 * i)),
        )
        for i in range(6)
    ]
    vortex_flange = (
        cq.Workplane("XY")
        .workplane(offset=z_upper_plate_top - cfg.BLOWER_FLANGE_THICK)
        .center(cyc_x, cyc_y)
        .circle(cfg.BLOWER_FLANGE_PCD / 2.0 + 15.0)
        .circle(duct_r_in)
        .extrude(cfg.BLOWER_FLANGE_THICK)
    )
    for bx, by in flange_pts:
        flange_hole = (
            cq.Workplane("XY")
            .workplane(offset=z_upper_plate_top - cfg.BLOWER_FLANGE_THICK - 2.0)
            .center(bx, by)
            .circle(cfg.COVER_BOLT_HOLE_DIA / 2.0)
            .extrude(cfg.BLOWER_FLANGE_THICK + 4.0)
        )
        vortex_flange = vortex_flange.cut(flange_hole)

    # 6. Support Ears resting on top of the Z = 500 mm Bracket Arms (Z = 505 to 511 mm)
    z_low_arm_top = z_low_arm + (cfg.T / 2.0)         # 505.0 mm
    ear_thick = 6.0
    ear_span_x = cfg.L - cfg.T                        # 990.0 mm (reaches both side arms)
    ear_bar = (
        cq.Workplane("XY")
        .box(ear_span_x, 60.0, ear_thick)
        .translate((cfg.L / 2.0, cyc_y, z_low_arm_top + ear_thick / 2.0))
    )
    # Cut the ear bar with a mid-wall-radius plug so the ear ends embed halfway
    # into the cylinder wall. Cutting with cyc_r_in left the ear face coincident
    # with the inner wall, which made the union in step 9 below produce an
    # invalid solid (Phase 1 bisect: every piece valid, +support_ears invalid).
    ear_plug_r = (cyc_r_out + cyc_r_in) / 2.0
    cyc_outer_plug = (
        cq.Workplane("XY")
        .workplane(offset=z_cyl_bot)
        .center(cyc_x, cyc_y)
        .circle(ear_plug_r)
        .extrude(cyc_cyl_h)
    )
    support_ears = ear_bar.cut(cyc_outer_plug)

    cyclone_assembly = (
        cyc_cyl
        .union(cyc_lid)
        .union(cyc_cone)
        .union(cyc_spout)
        .cut(inlet_bore_cutter)
        .union(inlet_duct)
        .cut(vortex_bore_cutter)
        .union(vortex_pipe)
        .union(vortex_flange)
        .union(support_ears)
    )

    # 7. 200 mm Suction Blower Mounted on Upper Rear Bracket (Z = 1205 mm)
    plate_thick = 6.0
    blower_base = (
        cq.Workplane("XY")
        .box(440.0, 380.0, plate_thick)
        .translate((cyc_x, cyc_y, z_upper_plate_top + plate_thick / 2.0))
    )
    base_hole = (
        cq.Workplane("XY")
        .workplane(offset=z_upper_plate_top - 2.0)
        .center(cyc_x, cyc_y)
        .circle(duct_r_in)
        .extrude(plate_thick + 4.0)
    )
    blower_base = blower_base.cut(base_hole)
    # Bolt holes: 6x M8 through to the vortex flange (same PCD/angles), plus
    # 4x M8 down into the frame support rails (cfg.BLOWER_RAIL_XS / MOUNT_YS)
    for bx, by in flange_pts + [
        (rx, ry) for rx in cfg.BLOWER_RAIL_XS for ry in cfg.BLOWER_MOUNT_YS
    ]:
        mount_hole = (
            cq.Workplane("XY")
            .workplane(offset=z_upper_plate_top - 2.0)
            .center(bx, by)
            .circle(cfg.COVER_BOLT_HOLE_DIA / 2.0)
            .extrude(plate_thick + 4.0)
        )
        blower_base = blower_base.cut(mount_hole)

    # Intake transition collar (Z = 1211 to 1261 mm)
    z_fan_bot = z_upper_plate_top + plate_thick + 50.0  # 1261.0 mm
    fan_intake = (
        cq.Workplane("XY")
        .workplane(offset=z_upper_plate_top + plate_thick)
        .center(cyc_x, cyc_y)
        .circle(duct_r_out)
        .circle(duct_r_in)
        .extrude(50.0)
    )

    # Centrifugal Fan Housing (OD = 340 mm keeps 50 mm clearance from Y = 750 wall)
    fan_r_out = 170.0
    fan_h = 160.0
    fan_housing = (
        cq.Workplane("XY")
        .workplane(offset=z_fan_bot)
        .center(cyc_x, cyc_y)
        .circle(fan_r_out)
        .extrude(fan_h)
    )

    # 200 mm Side Exhaust Port pointing toward +Y (away from operator)
    z_fan_mid = z_fan_bot + (fan_h / 2.0)             # 1341.0 mm
    exhaust_plane = cq.Plane(
        origin=(cyc_x + 70.0, cyc_y, z_fan_mid),
        xDir=(-1, 0, 0),
        normal=(0, 1, 0),
    )
    exhaust_port = (
        cq.Workplane(exhaust_plane)
        .circle(duct_r_out)
        .circle(duct_r_in)
        .extrude(230.0)
    )

    # Top-mounted Direct-Drive Electric Motor (Z = 1421 to 1601 mm)
    motor_body = (
        cq.Workplane("XY")
        .workplane(offset=z_fan_bot + fan_h)
        .center(cyc_x, cyc_y)
        .circle(85.0)
        .extrude(180.0)
    )

    blower_assembly = (
        blower_base
        .union(fan_intake)
        .union(fan_housing)
        .union(exhaust_port)
        .union(motor_body)
    )

    return cyclone_assembly.val(), blower_assembly.val()


if __name__ == "__main__":
    from ocp_vscode import show, Camera
    cyclone, blower = build_cyclone_blower()
    show(
        cyclone,
        blower,
        names=["CycloneSeparator_200mm", "SuctionBlower_200mm"],
        colors=["mediumpurple", "orangered"],
        reset_camera=Camera.RESET,
    )