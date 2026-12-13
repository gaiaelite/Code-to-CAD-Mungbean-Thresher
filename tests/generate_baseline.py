"""Phase 0 baseline generator (read-only w.r.t. geometry).

Builds every part in memory via the assembly registry (PART_SPECS, grouped
by builder), records per-part validity / solids / volume / bounding box, the
config interface values, and the registry name profiles (canonical vs.
presentation/cutaway aliases). Writes:
  tests/baseline_geometry.json  (machine-readable snapshot)
  tests/baseline_geometry.md    (human-readable table)

This script never modifies thresher_cad/*.py, parts/, exports/, or
freecad_live/. Run from the repo root:
  .\\.venv\\Scripts\\python.exe tests\\generate_baseline.py
"""

import argparse
import importlib.metadata
import json
import pathlib
import platform
import subprocess
import sys
import time
import traceback

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
THRESHER_DIR = REPO_ROOT / "thresher_cad"
sys.path.insert(0, str(THRESHER_DIR))

import config as cfg  # noqa: E402
from assembly import PART_SPECS, assembly_entries, to_shapes  # noqa: E402

# Builder groups are derived from PART_SPECS in main() (11 builders, 17 parts).

INTERFACE_CONSTANTS = [
    "L", "W", "H", "TOP_THICK", "TOP_SURFACE_Z",
    "CYL_DIA", "CYL_LEN", "CYL_CENTER_Z", "CYL_START_X", "CYL_END_X",
    "SHAFT_DIA", "SHAFT_R", "SHAFT_LEN", "COVER_BORE_DIA", "WALL_SHAFT_BORE_DIA",
    "PULLEY_OD", "PULLEY_THICK",
    "HOLE_DIA", "HOLE_PITCH",
    "FUNNEL_BASE_W", "FUNNEL_TOP_W", "FUNNEL_H",
    "EXIT_CHUTE_TOP_OUT_X", "EXIT_CHUTE_TOP_OUT_Y", "EXIT_CHUTE_BOT_X", "EXIT_CHUTE_BOT_Y",
    "BLOWER_DUCT_OD", "CYCLONE_OD",
]


def r3(x):
    return round(float(x), 3)


def shape_record(name, shape):
    bb = shape.BoundingBox()
    return {
        "name": name,
        "valid": bool(shape.isValid()),
        "solids": len(shape.Solids()),
        "volume_mm3": r3(shape.Volume()),
        "bbox_mm": {
            "min": [r3(bb.xmin), r3(bb.ymin), r3(bb.zmin)],
            "max": [r3(bb.xmax), r3(bb.ymax), r3(bb.zmax)],
            "lengths": [r3(bb.xlen), r3(bb.ylen), r3(bb.zlen)],
        },
    }


def git_head():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", default=str(REPO_ROOT / "tests" / "baseline_geometry.json"))
    parser.add_argument("--output-md", default=str(REPO_ROOT / "tests" / "baseline_geometry.md"))
    parser.add_argument("--no-write", action="store_true", help="print summary only, write nothing")
    args = parser.parse_args()

    started = time.time()

    # Name profiles from the registry (dummy shapes; only names are read).
    dummy = {spec.key: None for spec in PART_SPECS}
    canonical = [e.name for e in assembly_entries("canonical", parts=dummy)]
    step_names = list(canonical)  # export_step consumes the canonical profile
    presentation_names = [e.name for e in assembly_entries("presentation", parts=dummy)]
    cutaway_names = [e.name for e in assembly_entries("cutaway", parts=dummy)]

    # Group specs by builder (preserving registry order) so each builder is
    # called once and one failing builder does not stop the others.
    builder_groups = []
    for spec in PART_SPECS:
        if builder_groups and builder_groups[-1][0] is spec.builder:
            builder_groups[-1][1].append(spec)
        else:
            builder_groups.append((spec.builder, [spec]))

    parts = []
    builder_errors = []
    for builder_fn, group_specs in builder_groups:
        t0 = time.time()
        label = f"{builder_fn.__module__}.{builder_fn.__name__}"
        try:
            shapes = to_shapes(builder_fn())
        except Exception:
            builder_errors.append({
                "module": builder_fn.__module__,
                "function": builder_fn.__name__,
                "error": traceback.format_exc(limit=8),
            })
            print(f"ERROR {label} failed (recorded, continuing)")
            continue
        if len(shapes) != len(group_specs):
            builder_errors.append({
                "module": builder_fn.__module__,
                "function": builder_fn.__name__,
                "error": f"return count mismatch: expected {len(group_specs)}, got {len(shapes)}",
            })
        for spec, shape in zip(group_specs, shapes):
            record = shape_record(spec.name, shape)
            record["builder"] = label
            parts.append(record)
        print(f"built {label}: {len(shapes)} shape(s) in {time.time() - t0:.1f}s")

    if parts:
        envelope_min = [min(p["bbox_mm"]["min"][i] for p in parts) for i in range(3)]
        envelope_max = [max(p["bbox_mm"]["max"][i] for p in parts) for i in range(3)]
    else:
        envelope_min = envelope_max = None

    def alias_diff(aliases):
        diffs = []
        for i, (canon, alias) in enumerate(zip(canonical, aliases)):
            if canon != alias:
                diffs.append({"index": i, "canonical": canon, "alias": alias})
        return diffs

    baseline = {
        "phase": 0,
        "description": "Frozen geometry baseline before refactoring. Regenerate with tests/generate_baseline.py; do not hand-edit.",
        "source_commit_at_generation": git_head(),
        "python": platform.python_version(),
        "cadquery": importlib.metadata.version("cadquery"),
        "units": "mm",
        "elapsed_seconds": r3(time.time() - started),
        "counts": {
            "builders": len(builder_groups),
            "expected_parts": len(PART_SPECS),
            "recorded_parts": len(parts),
            "valid_parts": sum(1 for p in parts if p["valid"]),
            "invalid_parts": [p["name"] for p in parts if not p["valid"]],
            "builder_errors": [e["module"] for e in builder_errors],
        },
        "envelope_mm": {"min": envelope_min, "max": envelope_max},
        "total_volume_mm3_sum_of_parts": r3(sum(p["volume_mm3"] for p in parts)),
        "interfaces_from_config": {
            name: getattr(cfg, name) for name in INTERFACE_CONSTANTS if hasattr(cfg, name)
        },
        "name_lists": {
            "canonical_main_assembly": canonical,
            "export_step": step_names,
            "export_step_matches_canonical": step_names == canonical,
            "presentation_aliases": presentation_names,
            "presentation_diffs_vs_canonical": alias_diff(presentation_names),
            "cutaway_aliases": cutaway_names,
            "cutaway_diffs_vs_canonical": alias_diff(cutaway_names),
            "render_views": {
                "mode": "registry_shapes_no_names",
                "note": "render_views.py consumes build_parts().values() in registry order with no part names.",
            },
        },
        "builder_errors": builder_errors,
        "parts": parts,
    }

    print("\n=== BASELINE SUMMARY ===")
    for p in parts:
        bb = p["bbox_mm"]["lengths"]
        print(f"{'OK ' if p['valid'] else 'BAD'} {p['name']}: solids={p['solids']} "
              f"vol={p['volume_mm3']:.0f} bbox={bb[0]:.0f}x{bb[1]:.0f}x{bb[2]:.0f}")
    print(f"valid: {baseline['counts']['valid_parts']}/{len(parts)}  "
          f"invalid: {baseline['counts']['invalid_parts']}  "
          f"builder_errors: {baseline['counts']['builder_errors']}")

    if not args.no_write:
        md = render_markdown(baseline)
        pathlib.Path(args.output_json).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(args.output_json).write_text(
            json.dumps(baseline, indent=2) + "\n", encoding="utf-8"
        )
        pathlib.Path(args.output_md).write_text(md, encoding="utf-8")
        print(f"\nwrote {args.output_json}")
        print(f"wrote {args.output_md}")


def render_markdown(b):
    lines = []
    lines.append("# Phase 0 — Geometry baseline (frozen)")
    lines.append("")
    lines.append("Generated by `tests/generate_baseline.py`. Do not hand-edit; "
                 "regenerate intentionally and explain the delta in the commit message.")
    lines.append("")
    lines.append(f"- Source commit at generation: `{b['source_commit_at_generation']}`")
    lines.append(f"- Python {b['python']} · CadQuery {b['cadquery']} · units: mm")
    lines.append(f"- Valid parts: **{b['counts']['valid_parts']}/{b['counts']['recorded_parts']}** "
                 f"(invalid: {b['counts']['invalid_parts'] or 'none'}; "
                 f"builder errors: {b['counts']['builder_errors'] or 'none'})")
    lines.append(f"- Overall envelope (mm): min {b['envelope_mm']['min']} · max {b['envelope_mm']['max']}")
    lines.append("")
    lines.append("| # | Part (canonical name) | Builder | Valid | Solids | Volume (mm³) | BBox lengths X×Y×Z (mm) | BBox min | BBox max |")
    lines.append("|---:|---|---|---|---:|---:|---|---|---|")
    for i, p in enumerate(b["parts"]):
        bb = p["bbox_mm"]
        lines.append(
            f"| {i} | `{p['name']}` | `{p['builder']}` | {p['valid']} | {p['solids']} "
            f"| {p['volume_mm3']:.0f} | {bb['lengths'][0]:.0f}×{bb['lengths'][1]:.0f}×{bb['lengths'][2]:.0f} "
            f"| {bb['min']} | {bb['max']} |"
        )
    lines.append("")
    lines.append("## Part-name lists (Phase 0 snapshot of the duplication)")
    lines.append("")
    lines.append(f"- Canonical (`main_assembly.py`): {len(b['name_lists']['canonical_main_assembly'])} names")
    lines.append(f"- `export_step.py` matches canonical: {b['name_lists']['export_step_matches_canonical']}")
    for label, key in [("presentation", "presentation_diffs_vs_canonical"),
                       ("cutaway", "cutaway_diffs_vs_canonical")]:
        diffs = b["name_lists"][key]
        lines.append(f"- `{label}` alias diffs vs canonical: {len(diffs)}")
        for d in diffs:
            lines.append(f"  - [{d['index']}] `{d['canonical']}` → `{d['alias']}`")
    lines.append(f"- `render_views.py`: {b['name_lists']['render_views']['note']}")
    lines.append("")
    lines.append("## Interfaces from config.py at generation")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps(b["interfaces_from_config"], indent=2))
    lines.append("```")
    lines.append("")
    if b["builder_errors"]:
        lines.append("## Builder errors")
        lines.append("")
        for e in b["builder_errors"]:
            lines.append(f"- `{e['module']}.{e['function']}`: {e['error'].splitlines()[-1] if e['error'] else ''}")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
