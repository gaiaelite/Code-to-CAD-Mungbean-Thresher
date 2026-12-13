import cadquery as cq
import config as cfg
from cq_helpers import rect_bolt_positions, rect_flange_bolt_positions


def build_surface_top() -> cq.Shape:
    deck = (
        cq.Workplane("XY")
        .box(cfg.L, cfg.W, cfg.TOP_THICK)
        .faces(">Z")
        .workplane()
        .rect(cfg.CUTOUT_SIZE, cfg.CUTOUT_SIZE)
        .cutThruAll()
        .translate((cfg.L / 2, cfg.W / 2, cfg.H + cfg.TOP_THICK / 2))
    )
    # M6 bolt holes matching the walls' top flange ring (global X/Y positions)
    for bx, by in rect_flange_bolt_positions():
        bolt_hole = (
            cq.Workplane("XY")
            .workplane(offset=cfg.H - 2.0)
            .center(bx, by)
            .circle(cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
            .extrude(cfg.TOP_THICK + 4.0)
        )
        deck = deck.cut(bolt_hole)
    # Funnel base-flange bolt holes (544 mm square pattern, matching funnel.py)
    for bx, by in rect_bolt_positions(cfg.L / 2.0, cfg.W / 2.0, 544.0, 544.0):
        bolt_hole = (
            cq.Workplane("XY")
            .workplane(offset=cfg.H - 2.0)
            .center(bx, by)
            .circle(cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
            .extrude(cfg.TOP_THICK + 4.0)
        )
        deck = deck.cut(bolt_hole)
    return deck.val()


if __name__ == "__main__":
    from ocp_vscode import show
    show(build_surface_top(), names=["SurfaceTop"], colors=["burlywood"])