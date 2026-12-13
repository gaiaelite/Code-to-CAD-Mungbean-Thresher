import time
from pathlib import Path

import cadquery as cq
import config as cfg
from assembly import assembly_entries, build_parts

# Parts sliced by the cutaway: front half (Y = 0 to 375 mm) removed so the
# internal drum, baffles, and drop path are fully visible.
CUTAWAY_KEYS = frozenset({"external_walls", "exit_funnel", "aspirator_hood"})


def _apply_cutaway(parts):
    """Return a copy of the {key: shape} dict with CUTAWAY_KEYS sliced."""
    y_min = -50.0
    y_max = cfg.W / 2.0  # 375.0 mm centerline
    z_min = 400.0
    z_max = cfg.H + 20.0

    front_cutter = (
        cq.Workplane("XY")
        .box(cfg.L + 100.0, y_max - y_min, z_max - z_min)
        .translate((cfg.L / 2.0, (y_min + y_max) / 2.0, (z_min + z_max) / 2.0))
        .val()
    )

    cut_parts = dict(parts)
    for key in CUTAWAY_KEYS:
        if key in cut_parts:
            cut_parts[key] = cut_parts[key].cut(front_cutter)
    return cut_parts


def export_cutaway_glb():
    start_time = time.time()

    repo_root = Path(__file__).resolve().parent.parent
    exports_dir = repo_root / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)

    print("Building cutaway assembly for PowerPoint...")
    parts = _apply_cutaway(build_parts())
    entries = assembly_entries("cutaway", parts=parts)

    assy = cq.Assembly(name="MungbeanThresher_Cutaway_v01")
    for entry in entries:
        assy.add(entry.shape, name=entry.name, color=cq.Color(*entry.color))

    glb_path = exports_dir / "MungbeanThresher_Cutaway_3D.glb"
    print(f"Writing PowerPoint cutaway 3D model to: {glb_path}")
    assy.save(str(glb_path))

    size_mb = glb_path.stat().st_size / (1024.0 * 1024.0)
    elapsed = time.time() - start_time
    print(f"Done in {elapsed:.1f}s! File size: {size_mb:.2f} MB")


if __name__ == "__main__":
    export_cutaway_glb()
