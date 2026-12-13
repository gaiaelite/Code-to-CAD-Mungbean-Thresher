"""Phase 0 baseline generator (read-only w.r.t. geometry).

Builds every part in memory via the 11 builder modules, records per-part
validity / solids / volume / bounding box, the config interface values, and
the part-name lists used by main_assembly.py and the STEP/GLB exporters
(canonical vs. presentation/cutaway aliases). Writes:
  tests/baseline_geometry.json  (machine-readable snapshot)
  tests/baseline_geometry.md    (human-readable table)

This script never modifies thresher_cad/*.py, parts/, exports/, or
freecad_live/. Run from the repo root:
  .\\.venv\\Scripts\\python.exe tests\\generate_baseline.py
"""

import argparse
import ast
import importlib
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

import cadquery as cq  # noqa: E402
import config as cfg  # noqa: E402

# Builder order and expected return counts. Flattened shapes are paired, in
# order, with the canonical names parsed from main_assembly.py (17 total).
BUILDERS = [
    ("frame", "build_frame", 1),
    ("surface_top", "build_surface_top", 1),
    ("drum", "build_drum_assembly", 3),
    ("bearings", "build_bearings", 1),
    ("shaft_assembly", "build_shaft_assembly", 2),
    ("funnel", "build_funnel", 1),
    ("exit_funnel", "build_exit_funnel", 1),
    ("external_walls", "build_external_walls", 1),
    ("aspirator_hood", "build_aspirator_hood", 1),
    ("cyclone_blower", "build_cyclone_blower", 2),
    ("motor_mount", "build_motor_mount", 3),
]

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


def to_shape(obj):
    return obj.val() if isinstance(obj, cq.Workplane) else obj


def to_shapes(result):
    if isinstance(result, tuple):
        return [to_shape(o) for o in result]
    return [to_shape(result)]


def extract_name_list(path):
    """Largest list-of-tuples in a file whose 2nd element is a string literal."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    best = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.List):
            continue
        names = []
        for elt in node.elts:
            if isinstance(elt, ast.Tuple) and len(elt.elts) >= 2:
                second = elt.elts[1]
                if isinstance(second, ast.Constant) and isinstance(second.value, str):
                    names.append(second.value)
        if len(names) > len(best):
            best = names
    return best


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

    canonical = extract_name_list(THRESHER_DIR / "main_assembly.py")
    step_names = extract_name_list(THRESHER_DIR / "export_step.py")
    presentation_names = extract_name_list(THRESHER_DIR / "export_presentation_3d.py")
    cutaway_names = extract_name_list(THRESHER_DIR / "export_cutaway_3d.py")

    parts = []
    builder_errors = []
    shape_cursor = 0
    for module_name, fn_name, expected_count in BUILDERS:
        t0 = time.time()
        try:
            module = importlib.import_module(module_name)
            shapes = to_shapes(getattr(module, fn_name)())
        except Exception:
            builder_errors.append({
                "module": module_name,
                "function": fn_name,
                "error": traceback.format_exc(limit=8),
            })
            print(f"ERROR {module_name}.{fn_name} failed (recorded, continuing)")
            continue
        if len(shapes) != expected_count:
            builder_errors.append({
                "module": module_name,
                "function": fn_name,
                "error": f"return count mismatch: expected {expected_count}, got {len(shapes)}",
            })
        for shape in shapes:
            idx = shape_cursor
            name = canonical[idx] if idx < len(canonical) else f"unnamed_{idx}"
            record = shape_record(name, shape)
            record["builder"] = f"{module_name}.{fn_name}"
            parts.append(record)
            shape_cursor += 1
        print(f"built {module_name}.{fn_name}: {len(shapes)} shape(s) in {time.time() - t0:.1f}s")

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
            "builders": len(BUILDERS),
            "expected_parts": sum(c for _, _, c in BUILDERS),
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
                "mode": "positional_shapes_no_names",
                "note": "render_views.py assembles 17 shapes in builder order with no part names (shapes list).",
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
