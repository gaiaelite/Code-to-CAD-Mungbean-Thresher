import argparse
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


def export_budget_step():
    """Budget-profile assembly STEP only (no per-part files, no premium overwrite)."""
    from budget_profile import BUDGET_EXCLUDE_PARTS, control_overrides, frame_overrides
    from main_assembly import _to_rgb_float, build_entries

    start_time = time.time()
    repo_root = Path(__file__).resolve().parent.parent
    out_path = repo_root / "exports" / "budget" / "MungbeanThresher_BudgetAssembly.step"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print("Building budget assembly (PHP 40k profile)...")
    entries = build_entries(exclude=BUDGET_EXCLUDE_PARTS,
                            overrides={**frame_overrides(), **control_overrides()})
    assy = cq.Assembly(name="MungbeanThresher_BudgetAssembly")
    for shape, name, color in entries:
        assy.add(shape, name=name, color=cq.Color(*_to_rgb_float(color)))
    assy.save(str(out_path))
    print(f"Exported {len(entries)}-part budget assembly to: {out_path}")
    print(f"Done in {time.time() - start_time:.1f}s!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export STEP files for the main assembly.")
    parser.add_argument("--profile", choices=["premium", "budget"], default="premium",
                        help="premium = all parts + full assembly; budget = PHP 40k assembly only")
    args = parser.parse_args()
    if args.profile == "budget":
        export_budget_step()
    else:
        export_all_step()
