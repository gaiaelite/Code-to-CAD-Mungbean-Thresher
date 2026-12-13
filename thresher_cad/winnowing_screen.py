import math

import cadquery as cq
import config as cfg


def build_winnowing_screen() -> cq.Shape:
    """Static inclined framed perforated panel inside the aspirator hood.

    Built flat in local XY (width X, slope length Y, thickness Z), then rotated
    -30 deg about X and placed so its front (high) edge sits at the exit-chute
    outlet (Z=600, Y=275) sloping down/back toward the duct (back edge Z~485).
    Beans landing near the high edge travel down the incline and fall through
    the Ø6 perforations; husks are carried along the panel into the back duct.
    Side frame bars bolt to inclined rails welded inside the hood (4x M6,
    perpendicular to the panel, at local (±233, ±60)).
    """
    thick = cfg.SCREEN_MESH_THICK
    frame_w = cfg.SCREEN_FRAME_W
    panel_w = cfg.SCREEN_PANEL_W
    slope_len = cfg.SCREEN_SLOPE_LEN

    # Perimeter frame bars
    panel = cq.Workplane("XY").box(frame_w, slope_len, thick).translate(
        (-(panel_w / 2.0 - frame_w / 2.0), 0, 0)
    )
    panel = panel.union(
        cq.Workplane("XY").box(frame_w, slope_len, thick).translate(
            (panel_w / 2.0 - frame_w / 2.0, 0, 0)
        )
    )
    panel = panel.union(
        cq.Workplane("XY").box(panel_w, frame_w, thick).translate(
            (0, slope_len / 2.0 - frame_w / 2.0, 0)
        )
    )
    panel = panel.union(
        cq.Workplane("XY").box(panel_w, frame_w, thick).translate(
            (0, -(slope_len / 2.0 - frame_w / 2.0), 0)
        )
    )

    # Perforated mesh infill (Ø6 holes, 9 mm pitch, staggered rows)
    mesh_w = panel_w - 2.0 * frame_w
    mesh_l = slope_len - 2.0 * frame_w
    mesh = cq.Workplane("XY").box(mesh_w, mesh_l, thick)
    pitch = cfg.SCREEN_HOLE_PITCH
    row_dy = pitch * math.sin(math.radians(60.0))
    punches = []
    row = 0
    y = -mesh_l / 2.0 + pitch / 2.0
    while y < mesh_l / 2.0:
        x_offset = (pitch / 2.0) if row % 2 else 0.0
        x = -mesh_w / 2.0 + pitch / 2.0 + x_offset
        while x < mesh_w / 2.0 - pitch / 4.0:
            pin = (
                cq.Workplane("XY")
                .workplane(offset=-2.0)
                .center(x, y)
                .circle(cfg.SCREEN_HOLE_DIA / 2.0)
                .extrude(thick + 4.0)
            )
            punches.append(pin.val())
            x += pitch
        y += row_dy
        row += 1
    mesh = mesh.cut(cq.Workplane(obj=cq.Compound.makeCompound(punches)))
    panel = panel.union(mesh)

    # Bolt holes in the side frame bars (aligned with hood support rails)
    bolt_x = panel_w / 2.0 - frame_w / 2.0
    for bx in (-bolt_x, bolt_x):
        for by in (-60.0, 60.0):
            bolt_hole = (
                cq.Workplane("XY")
                .workplane(offset=-2.0)
                .center(bx, by)
                .circle(cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
                .extrude(thick + 4.0)
            )
            panel = panel.cut(bolt_hole)

    # Rotate to the 30-degree incline and place: front edge at the exit outlet
    # (z_top = 600), centre at mid-slope.
    z_top = cfg.CYL_CENTER_Z - (cfg.CYL_DIA / 2.0) - cfg.EXIT_CHUTE_H  # 600.0
    center_z = z_top - (slope_len / 2.0) * math.sin(math.radians(cfg.SCREEN_ANGLE_DEG))
    panel = panel.rotate((0, 0, 0), (1, 0, 0), -cfg.SCREEN_ANGLE_DEG).translate(
        (cfg.L / 2.0, cfg.W / 2.0, center_z)
    )
    return panel.val()


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    show(
        build_winnowing_screen(),
        names=["WinnowingScreen_500x200"],
        colors=["peru"],
        reset_camera=Camera.RESET,
    )
