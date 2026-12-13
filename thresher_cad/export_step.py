import time
from pathlib import Path

import cadquery as cq

from assembly import assembly_entries


def export_all_step():
    start_time = time.time()

    repo_root = Path(__file__).resolve().parent.parent
    parts_dir = repo_root / "parts"
    exports_dir = repo_root / "exports"
    parts_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    print("Building 3D CAD sub-assemblies...")
    entries = assembly_entries("canonical")

    assy = cq.Assembly(name="MungbeanThresher_FullAssembly")

    print(f"\nExporting {len(entries)} individual STEP files to: {parts_dir}")
    for entry in entries:
        out_path = parts_dir / f"{entry.name}.step"
        cq.exporters.export(entry.shape, str(out_path), exportType="STEP")
        assy.add(entry.shape, name=entry.name, color=cq.Color(*entry.color))
        print(f"  [OK] {out_path.name}")

    full_assembly_path = exports_dir / "MungbeanThresher_FullAssembly.step"
    print(f"\nExporting colored assembly STEP to: {full_assembly_path}")
    assy.save(str(full_assembly_path))

    elapsed = time.time() - start_time
    print(f"Done in {elapsed:.1f}s!")


if __name__ == "__main__":
    export_all_step()
