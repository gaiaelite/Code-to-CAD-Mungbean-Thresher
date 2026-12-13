import time
from pathlib import Path

import cadquery as cq

from assembly import assembly_entries


def export_3d_presentation():
    start_time = time.time()

    repo_root = Path(__file__).resolve().parent.parent
    exports_dir = repo_root / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)

    print("Building 3D assembly for presentation export...")
    # Presentation profile: legacy GLB display names, and ExternalWalls at
    # Alpha = 0.25 so viewers can see the internal drum and baffles.
    entries = assembly_entries("presentation")

    assy = cq.Assembly(name="MungbeanThresher_v01")
    for entry in entries:
        assy.add(entry.shape, name=entry.name, color=cq.Color(*entry.color))

    glb_path = exports_dir / "MungbeanThresher_3D_Presentation.glb"
    print(f"Writing interactive 3D model to: {glb_path}")
    assy.save(str(glb_path))

    size_mb = glb_path.stat().st_size / (1024.0 * 1024.0)
    elapsed = time.time() - start_time
    print(f"Done in {elapsed:.1f}s! File size: {size_mb:.2f} MB")


if __name__ == "__main__":
    export_3d_presentation()
