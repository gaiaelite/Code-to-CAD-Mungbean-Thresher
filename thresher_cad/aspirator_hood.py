import math

import cadquery as cq
import config as cfg
from cq_helpers import rect_bolt_positions


def build_aspirator_hood() -> cq.Workplane:
    box_x = cfg.ASPIRATOR_X
    box_y = cfg.ASPIRATOR_Y
    box_h = cfg.ASPIRATOR_H
    thick = cfg.ASPIRATOR_THICK
    pipe_od = cfg.BLOWER_DUCT_OD
    collar_len = cfg.BLOWER_COLLAR_LEN

    z_top = cfg.CYL_CENTER_Z - (cfg.CYL_DIA / 2.0) - cfg.EXIT_CHUTE_H  # 600.0 mm
    center_z = z_top - (box_h / 2.0)                                   # 525.0 mm

    # 1. Main open-bottom rectangular hood (Z = 450 to 600 mm)
    outer_box = cq.Workplane("XY").box(box_x + 2.0 * thick, box_y + 2.0 * thick, box_h)
    inner_cut = cq.Workplane("XY").box(box_x, box_y, box_h + 4.0)
    hood = outer_box.cut(inner_cut).translate((cfg.L / 2.0, cfg.W / 2.0, center_z))

    # Top outward flange (20 mm wide) for bolting directly under exit_funnel at Z = 600 mm
    flange_w = 20.0
    flange_outer = cq.Workplane("XY").box(
        box_x + 2.0 * thick + 2.0 * flange_w,
        box_y + 2.0 * thick + 2.0 * flange_w,
        thick,
    )
    flange_inner = cq.Workplane("XY").box(box_x, box_y, thick + 4.0)
    top_flange = flange_outer.cut(flange_inner).translate(
        (cfg.L / 2.0, cfg.W / 2.0, z_top - thick / 2.0)
    )
    hood = hood.union(top_flange)
    # M6 bolt holes through the top flange (matching exit-funnel bottom flange)
    for bx, by in rect_bolt_positions(cfg.L / 2.0, cfg.W / 2.0, 523.0, 223.0):
        bolt_hole = (
            cq.Workplane("XY")
            .workplane(offset=z_top - thick - 2.0)
            .center(bx, by)
            .circle(cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
            .extrude(thick + 4.0)
        )
        hood = hood.cut(bolt_hole)

    # Inclined support rails for the winnowing screen, welded to the inner side
    # walls under the panel side bars (4x M6 holes align with screen bolts).
    _ang = math.radians(cfg.SCREEN_ANGLE_DEG)
    _screen_cz = z_top - (cfg.SCREEN_SLOPE_LEN / 2.0) * math.sin(_ang)
    _normal_off = -(cfg.SCREEN_MESH_THICK / 2.0 + cfg.SCREEN_RAIL_THICK / 2.0)
    _rail_cy = cfg.W / 2.0 + _normal_off * math.sin(_ang)
    _rail_cz = _screen_cz + _normal_off * math.cos(_ang)
    _bolt_x_rel = cfg.SCREEN_PANEL_W / 2.0 - cfg.SCREEN_FRAME_W / 2.0
    for _sign in (-1, 1):
        _rail_x = cfg.L / 2.0 + _sign * (_bolt_x_rel + 5.0)
        rail = (
            cq.Workplane("XY")
            .box(cfg.SCREEN_RAIL_W, cfg.SCREEN_SLOPE_LEN, cfg.SCREEN_RAIL_THICK)
            .rotate((0, 0, 0), (1, 0, 0), -cfg.SCREEN_ANGLE_DEG)
            .translate((_rail_x, _rail_cy, _rail_cz))
        )
        for _by in (-60.0, 60.0):
            _cutter = (
                cq.Workplane("XY")
                .workplane(offset=-6.0)
                .center(_sign * _bolt_x_rel, _by)
                .circle(cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
                .extrude(12.0)
                .rotate((0, 0, 0), (1, 0, 0), -cfg.SCREEN_ANGLE_DEG)
                .translate((cfg.L / 2.0, cfg.W / 2.0, _screen_cz))
            )
            rail = rail.cut(_cutter)
        hood = hood.union(rail)

    # 2. Front face (Y = 275 mm) open air-intake louver
    louver_w = box_x - 60.0  # 440.0 mm wide intake window
    louver_h = 90.0
    y_front_inner = cfg.W / 2.0 - box_y / 2.0  # 275.0 mm

    front_window = (
        cq.Workplane("XY")
        .box(louver_w, thick + 10.0, louver_h)
        .translate((cfg.L / 2.0, y_front_inner - thick / 2.0, center_z))
    )
    hood = hood.cut(front_window)

    # Three angled louver blades tilted downward toward outside so beans stay inside
    for slat_z in [center_z - 28.0, center_z, center_z + 28.0]:
        slat = (
            cq.Workplane("XY")
            .box(louver_w, 24.0, 2.0)
            .rotate((0, 0, 0), (1, 0, 0), -35.0)
            .translate((cfg.L / 2.0, y_front_inner - 2.0, slat_z))
        )
        hood = hood.union(slat)

    # 3. Back face (Y = 475 mm) rectangular-to-200mm round duct transition + collar
    y_back_inner = cfg.W / 2.0 + box_y / 2.0  # 475.0 mm
    y_back_outer = y_back_inner + thick       # 478.0 mm
    port_w = 240.0
    port_h = 136.0
    trans_len = 70.0
    pipe_r_out = pipe_od / 2.0
    pipe_r_in = pipe_r_out - thick
    pipe_center_z = z_top - pipe_r_out        # 500.0 mm (keeps top of 200mm pipe <= 600 mm)

    back_cutout = (
        cq.Workplane("XY")
        .box(port_w, thick + 10.0, port_h)
        .translate((cfg.L / 2.0, y_back_inner + thick / 2.0, center_z))
    )
    hood = hood.cut(back_cutout)

    # Explicit plane facing +Y (xDir = -X, yDir = +Z, normal = +Y)
    back_plane = cq.Plane(
        origin=(cfg.L / 2.0, y_back_outer, center_z),
        xDir=(-1, 0, 0),
        normal=(0, 1, 0),
    )

    trans_outer = (
        cq.Workplane(back_plane)
        .rect(port_w + 2.0 * thick, port_h + 2.0 * thick)
        .workplane(offset=trans_len)
        .center(0.0, pipe_center_z - center_z)
        .circle(pipe_r_out)
        .loft(ruled=True)
    )

    trans_inner = (
        cq.Workplane(back_plane)
        .workplane(offset=-2.0)
        .rect(port_w, port_h)
        .workplane(offset=trans_len + 4.0)
        .center(0.0, pipe_center_z - center_z)
        .circle(pipe_r_in)
        .loft(ruled=True)
    )

    collar_plane = cq.Plane(
        origin=(cfg.L / 2.0, y_back_outer + trans_len, pipe_center_z),
        xDir=(-1, 0, 0),
        normal=(0, 1, 0),
    )
    pipe_collar = (
        cq.Workplane(collar_plane)
        .circle(pipe_r_out)
        .circle(pipe_r_in)
        .extrude(collar_len)
    )

    return hood.union(trans_outer.cut(trans_inner)).union(pipe_collar).val()


def build_budget_aspirator_hood():
    """Budget-only hood (no aspiration): the Ø200 duct transition and blower
    collar are removed, the back port is closed, and a sloping pod-discharge
    chute plus a push-rod slot are added. Premium geometry is unchanged."""
    thick = cfg.ASPIRATOR_THICK
    box_x, box_y, box_h = cfg.ASPIRATOR_X, cfg.ASPIRATOR_Y, cfg.ASPIRATOR_H
    z_top = cfg.CYL_CENTER_Z - (cfg.CYL_DIA / 2.0) - cfg.EXIT_CHUTE_H
    center_z = z_top - (box_h / 2.0)
    y_back_inner = cfg.W / 2.0 + box_y / 2.0
    y_back_outer = y_back_inner + thick

    hood = cq.Workplane(obj=build_aspirator_hood())

    # 1. Remove the duct transition + blower collar beyond the back face
    hood = hood.cut(
        cq.Workplane("XY")
        .box(400.0, 300.0, 400.0)
        .translate((cfg.L / 2.0, y_back_outer + 150.0, center_z))
    )
    # 2. Close the old round-duct port with a back plate
    hood = hood.union(
        cq.Workplane("XY")
        .box(box_x, thick, box_h)
        .translate((cfg.L / 2.0, y_back_inner + thick / 2.0, center_z))
    )
    # 3. Pod discharge opening at the screen's back edge
    pod_w, pod_z0, pod_z1 = 260.0, 460.0, 530.0
    hood = hood.cut(
        cq.Workplane("XY")
        .box(pod_w, thick + 12.0, pod_z1 - pod_z0)
        .translate((cfg.L / 2.0, y_back_inner + thick / 2.0, (pod_z0 + pod_z1) / 2.0))
    )
    # 4. Pod chute: floor + side walls, sloping down and back
    chute = (
        cq.Workplane("XY").box(pod_w, 160.0, 6.0)
        .union(cq.Workplane("XY").box(6.0, 160.0, 60.0).translate((pod_w / 2.0 - 3.0, 0, 30.0)))
        .union(cq.Workplane("XY").box(6.0, 160.0, 60.0).translate((-(pod_w / 2.0 - 3.0), 0, 30.0)))
    )
    hood = hood.union(
        chute.rotate((0, 0, 0), (1, 0, 0), -20.0)
        .translate((cfg.L / 2.0, y_back_outer + 65.0, pod_z0 - 18.0))
    )
    # 5. Side slot for the shaker push rod
    hood = hood.cut(
        cq.Workplane("XY")
        .box(10.0, 40.0, 50.0)
        .translate((cfg.L / 2.0 - box_x / 2.0 - 1.5, 378.0, 550.0))
    )

    return hood.val()


if __name__ == "__main__":
    from ocp_vscode import show, Camera
    show(
        build_aspirator_hood(),
        names=["AspiratorHood_Z450_to_600"],
        colors=["teal"],
        reset_camera=Camera.RESET,
    )