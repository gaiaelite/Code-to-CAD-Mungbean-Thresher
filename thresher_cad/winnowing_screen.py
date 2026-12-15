import math

import cadquery as cq
import config as cfg
from cq_helpers import screen_mesh_holes


def _framed_perforated_panel(panel_w, slope_len, thick, frame_w):
    """Flat framed Ø{SCREEN_HOLE_DIA} perforated panel in local XY (width X,
    slope length Y, thickness Z), centred on the origin."""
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
    punches = []
    for x, y in screen_mesh_holes():
        pin = (
            cq.Workplane("XY")
            .workplane(offset=-2.0)
            .center(x, y)
            .circle(cfg.SCREEN_HOLE_DIA / 2.0)
            .extrude(thick + 4.0)
        )
        punches.append(pin.val())
    mesh = mesh.cut(cq.Workplane(obj=cq.Compound.makeCompound(punches)))
    return panel.union(mesh)


def _screen_center_z():
    slope_len = cfg.SCREEN_SLOPE_LEN
    z_top = cfg.CYL_CENTER_Z - (cfg.CYL_DIA / 2.0) - cfg.EXIT_CHUTE_H  # 600.0
    return z_top - (slope_len / 2.0) * math.sin(math.radians(cfg.SCREEN_ANGLE_DEG))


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

    panel = _framed_perforated_panel(panel_w, cfg.SCREEN_SLOPE_LEN, thick, frame_w)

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
    panel = panel.rotate((0, 0, 0), (1, 0, 0), -cfg.SCREEN_ANGLE_DEG).translate(
        (cfg.L / 2.0, cfg.W / 2.0, _screen_center_z())
    )
    return panel.val()


def _rod(p0, p1, r):
    """Solid cylinder from p0 to p1."""
    d = [b - a for a, b in zip(p0, p1)]
    length = math.sqrt(sum(x * x for x in d))
    return cq.Solid.makeCylinder(r, length, cq.Vector(*p0), cq.Vector(*d))


def build_budget_winnowing_screen() -> cq.Shape:
    """Budget-only: sliding Ø6 tray agitated by a cam on the drum shaft.

    Without the blower there is no air separation, so the tray is shaken
    mechanically: the Ø6 deck retains pods (they are longer than the holes) and
    lets beans and chaff fall through, while pods travel down-slope to the rear
    pod chute. The tray slides 20 mm in slots; a cam on the left drum-shaft stub
    drives a push-rod linkage. Premium geometry is unchanged.
    """
    thick = cfg.SCREEN_MESH_THICK
    frame_w = cfg.SCREEN_FRAME_W
    panel_w = cfg.SCREEN_PANEL_W

    tray = _framed_perforated_panel(panel_w, cfg.SCREEN_SLOPE_LEN, thick, frame_w)

    # Side tabs with 20 mm slide slots + pins (tray shakes in the hood rails)
    for sx in (-1, 1):
        tx = sx * (panel_w / 2.0 - 5.0)
        tab = cq.Workplane("XY").box(12.0, 34.0, thick).translate((tx, 0, 0))
        slot = (
            cq.Workplane("XY")
            .slot2D(20.0, 8.0, 90)
            .extrude(thick + 2.0)
            .translate((tx, 0, -(thick + 2.0) / 2.0))
        )
        tray = tray.union(tab.cut(slot))
        pin = (
            cq.Workplane("XY")
            .circle(4.0)
            .extrude(thick + 14.0)
            .translate((tx, 0, -(thick + 14.0) / 2.0))
        )
        tray = tray.union(pin)

    center_z = _screen_center_z()
    tray = tray.rotate((0, 0, 0), (1, 0, 0), -cfg.SCREEN_ANGLE_DEG).translate(
        (cfg.L / 2.0, cfg.W / 2.0, center_z)
    )

    # Cam-driven push rod: cam on the left shaft stub -> vertical rod -> elbow
    # -> horizontal rod to the tray's left tab.
    cam_x = -90.0
    shaft_y, shaft_z = cfg.W / 2.0, cfg.CYL_CENTER_Z
    pin_y = shaft_y + 8.0
    elbow_z = 560.0
    rod_x = cam_x + 15.0
    tab_x = cfg.L / 2.0 - (panel_w / 2.0 - frame_w / 2.0)

    solids = [tray.val()]
    # Cam disc (Ø60 x 10) + eccentric pin (Ø16)
    solids.append(cq.Workplane("YZ").circle(30.0).extrude(10.0).translate((cam_x - 5.0, shaft_y, shaft_z)).val())
    solids.append(_rod((cam_x + 5.0, pin_y, shaft_z), (cam_x + 25.0, pin_y, shaft_z), 8.0))
    # Vertical rod down to the elbow, then horizontal push rod to the tray
    solids.append(_rod((rod_x, pin_y, shaft_z - 10.0), (rod_x, pin_y, elbow_z), 5.0))
    solids.append(_rod((rod_x, pin_y, elbow_z), (tab_x, cfg.W / 2.0, center_z), 5.0))
    # Guide block tied to the left frame post, with a clearance hole for the rod
    guide = cq.Workplane("XY").box(75.0, 30.0, 30.0).translate((-37.5, pin_y, elbow_z))
    guide = guide.cut(
        cq.Workplane("YZ").circle(7.0).extrude(78.0).translate((-76.0, pin_y, elbow_z))
    )
    solids.append(guide.val())

    return cq.Compound.makeCompound(solids)


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    show(
        build_winnowing_screen(),
        names=["WinnowingScreen_500x200"],
        colors=["peru"],
        reset_camera=Camera.RESET,
    )
