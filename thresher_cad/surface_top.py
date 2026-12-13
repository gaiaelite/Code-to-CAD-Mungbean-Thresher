import cadquery as cq
import config as cfg


def build_surface_top() -> cq.Shape:
    return (
        cq.Workplane("XY")
        .box(cfg.L, cfg.W, cfg.TOP_THICK)
        .faces(">Z")
        .workplane()
        .rect(cfg.CUTOUT_SIZE, cfg.CUTOUT_SIZE)
        .cutThruAll()
        .translate((cfg.L / 2, cfg.W / 2, cfg.H + cfg.TOP_THICK / 2))
        .val()
    )


if __name__ == "__main__":
    from ocp_vscode import show
    show(build_surface_top(), names=["SurfaceTop"], colors=["burlywood"])