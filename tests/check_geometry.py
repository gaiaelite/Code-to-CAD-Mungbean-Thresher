"""Phase 2 geometry regression gate.

Builds all 17 parts through the assembly registry and fails (exit 1) if:
  - static config integrity fails: any getattr(cfg, ...) remains, any cfg.NAME
    is undefined in config.py, or any config constant is unused (allowlist:
    SHAFT_DIA, which derives SHAFT_R inside config.py);
  - any shape is invalid, has no solids, or has non-positive volume;
  - any part's volume/bounding box drifts from tests/golden_geometry.json
    beyond tolerance (volume 0.2% relative, bbox 0.1 mm absolute);
  - interface assertions fail (shaft/bore/seal fits from config, pulley
    bounding-box diameter vs PULLEY_OD, funnel-to-deck Z contiguity,
    shaft/seal/cover centre alignment).

Usage (from repo root):
  .\\.venv\\Scripts\\python.exe tests\\check_geometry.py
  .\\.venv\\Scripts\\python.exe tests\\check_geometry.py --keys cyclone,pulley
  .\\.venv\\Scripts\\python.exe tests\\check_geometry.py --update-golden   # intentional geometry changes only

--update-golden regenerates the golden file from the current build and
refuses to write if any shape is structurally invalid. Regenerating the
golden file is a deliberate, reviewed act: explain the geometry delta in
the commit message. This script never modifies thresher_cad/, parts/,
exports/, or freecad_live/.
"""

import argparse
import ast
import importlib.metadata
import json
import pathlib
import platform
import subprocess
import sys
import time

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
THRESHER_DIR = REPO_ROOT / "thresher_cad"
sys.path.insert(0, str(THRESHER_DIR))

import config as cfg  # noqa: E402
from assembly import PART_SPECS, build_parts  # noqa: E402

DEFAULT_GOLDEN = REPO_ROOT / "tests" / "golden_geometry.json"
VOLUME_REL_TOL = 0.002  # 0.2%
BBOX_ABS_TOL = 0.1  # mm


def r3(x):
    return round(float(x), 3)


def shape_record(spec, shape):
    bb = shape.BoundingBox()
    return {
        "key": spec.key,
        "name": spec.name,
        "builder": f"{spec.builder.__module__}.{spec.builder.__name__}",
        "valid": bool(shape.isValid()),
        "solids": len(shape.Solids()),
        "volume_mm3": r3(shape.Volume()),
        "bbox_mm": {
            "min": [r3(bb.xmin), r3(bb.ymin), r3(bb.zmin)],
            "max": [r3(bb.xmax), r3(bb.ymax), r3(bb.zmax)],
            "lengths": [r3(bb.xlen), r3(bb.ylen), r3(bb.zlen)],
        },
    }


UNUSED_CONFIG_ALLOWLIST = {"SHAFT_DIA"}  # used in config.py to derive SHAFT_R
# PEDAL_*/ENGINE_* are the archived Phase 2 variants
# (prototypes/phase2_variants/): intentionally unused by main thresher_cad/*.py,
# kept in config.py so the frozen prototypes still run. See prototypes README.
ARCHIVED_VARIANT_PREFIXES = ("PEDAL_", "ENGINE_")


def static_config_checks():
    """AST scan of thresher_cad/*.py for config-access integrity (Phase 4).

    Fails on: any getattr(cfg, ...) call, any cfg.NAME not defined in
    config.py, and any defined config constant never referenced as cfg.NAME
    (hasattr/getattr string references count as references, though getattr
    itself is banned). Returns a list of failure strings (empty = pass).
    """
    failures = []
    defined = {k for k in vars(cfg) if not k.startswith("_")}
    referenced = set()
    for path in sorted(THRESHER_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                    and node.value.id == "cfg"):
                referenced.add(node.attr)
                if node.attr not in defined:
                    failures.append(f"{path.name}:{node.lineno}: cfg.{node.attr} is not defined in config.py")
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ("getattr", "hasattr") and len(node.args) >= 2
                    and isinstance(node.args[0], ast.Name) and node.args[0].id == "cfg"
                    and isinstance(node.args[1], ast.Constant)
                    and isinstance(node.args[1].value, str)):
                referenced.add(node.args[1].value)
                if node.func.id == "getattr":
                    failures.append(f"{path.name}:{node.lineno}: getattr(cfg, {node.args[1].value!r}, ...) still used; use cfg.{node.args[1].value} directly")
    archived = {k for k in defined if k.startswith(ARCHIVED_VARIANT_PREFIXES)}
    unused = sorted(defined - referenced - UNUSED_CONFIG_ALLOWLIST - archived)
    if unused:
        failures.append(f"unused config constants (wire in or remove): {unused}")
    return failures


def git_head():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        return None


def approx(a, b, tol):
    return abs(a - b) <= tol


def interface_checks(parts, bbox_tol):
    """Return list of (label, ok, detail). Shape-based checks are skipped
    (reported as SKIP via omission) when the needed part wasn't built."""
    results = []

    def add(label, ok, detail):
        results.append((label, bool(ok), detail))

    seal_id = cfg.SHAFT_DIA + 2 * cfg.SEAL_CLEARANCE  # drum.py: seal bore = shaft + clearance/side
    add("shaft_dia < cover_through_bore_dia",
        cfg.SHAFT_DIA < cfg.COVER_THROUGH_BORE_DIA,
        f"shaft {cfg.SHAFT_DIA} < through-bore {cfg.COVER_THROUGH_BORE_DIA}")
    add("shaft_dia < wall_shaft_bore_dia",
        cfg.SHAFT_DIA < cfg.WALL_SHAFT_BORE_DIA,
        f"shaft {cfg.SHAFT_DIA} < wall bore {cfg.WALL_SHAFT_BORE_DIA}")
    add("seal fits: shaft < seal_id < seal pocket bore",
        cfg.SHAFT_DIA < seal_id < cfg.COVER_BORE_DIA,
        f"seal id {seal_id} (clearance {cfg.SEAL_CLEARANCE}/side), pocket bore {cfg.COVER_BORE_DIA}")
    add("seal width fits boss pocket",
        cfg.SEAL_WIDTH <= cfg.COVER_BOSS_LEN,
        f"seal {cfg.SEAL_WIDTH} <= boss {cfg.COVER_BOSS_LEN}")
    add("funnel_base == deck cutout",
        approx(cfg.FUNNEL_BASE_W, cfg.CUTOUT_SIZE, bbox_tol),
        f"funnel base {cfg.FUNNEL_BASE_W} vs cutout {cfg.CUTOUT_SIZE}")

    def bbox(key):
        return parts[key].BoundingBox()

    if "pulley" in parts:
        bb = bbox("pulley")
        add("pulley bbox diameter == PULLEY_OD",
            approx(bb.ylen, cfg.PULLEY_OD, bbox_tol) and approx(bb.zlen, cfg.PULLEY_OD, bbox_tol),
            f"bbox {bb.ylen:.1f} x {bb.zlen:.1f} vs PULLEY_OD {cfg.PULLEY_OD}")
    if "funnel" in parts and "surface_top" in parts:
        add("funnel sits on deck (funnel zmin == deck zmax)",
            approx(bbox("funnel").zmin, bbox("surface_top").zmax, bbox_tol),
            f"funnel zmin {bbox('funnel').zmin:.1f} vs deck zmax {bbox('surface_top').zmax:.1f}")
    for key in ("shaft_seals", "end_covers", "spiked_shaft"):
        if key in parts:
            bb = bbox(key)
            cy, cz = (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2
            add(f"{key} centred on shaft axis (Y=W/2, Z=CYL_CENTER_Z)",
                approx(cy, cfg.W / 2, bbox_tol) and approx(cz, cfg.CYL_CENTER_Z, bbox_tol),
                f"centre Y {cy:.1f} (W/2={cfg.W / 2}), Z {cz:.1f} (CYL_CENTER_Z={cfg.CYL_CENTER_Z})")
    if "shaft_seals" in parts:
        bb = bbox("shaft_seals")
        add("seal od (bbox Y/Z) == cover bore dia",
            approx(bb.ylen, cfg.COVER_BORE_DIA, bbox_tol) and approx(bb.zlen, cfg.COVER_BORE_DIA, bbox_tol),
            f"bbox {bb.ylen:.1f} x {bb.zlen:.1f} vs bore {cfg.COVER_BORE_DIA}")
    # Safety guards (2026-12-15): must enclose without fouling rotating parts.
    for gkey, rkey in [("belt_guard", "pulley"), ("belt_guard", "v_belt"),
                       ("belt_guard", "motor_unit"), ("belt_guard", "motor_bracket"),
                       ("shaft_end_guard", "spiked_shaft")]:
        if gkey in parts and rkey in parts:
            vol = parts[gkey].intersect(parts[rkey]).Volume()
            add(f"{gkey} clears {rkey}",
                approx(vol, 0.0, 0.5), f"intersect {vol:.1f} mm3")
    if "feed_throat_grate" in parts and "surface_top" in parts:
        add("feed grate above deck (grate zmin > deck zmax)",
            bbox("feed_throat_grate").zmin > bbox("surface_top").zmax,
            f"grate zmin {bbox('feed_throat_grate').zmin:.1f} vs deck zmax {bbox('surface_top').zmax:.1f}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--golden", default=str(DEFAULT_GOLDEN), help="golden JSON path")
    parser.add_argument("--update-golden", action="store_true",
                        help="regenerate golden file from current build (intentional changes only)")
    parser.add_argument("--keys", default=None,
                        help="comma-separated part keys to check (default: all)")
    parser.add_argument("--volume-tol", type=float, default=VOLUME_REL_TOL,
                        help="relative volume tolerance (default %(default)s)")
    parser.add_argument("--bbox-tol", type=float, default=BBOX_ABS_TOL,
                        help="bbox absolute tolerance in mm (default %(default)s)")
    args = parser.parse_args()

    keys = [k.strip() for k in args.keys.split(",")] if args.keys else None
    specs = [s for s in PART_SPECS if keys is None or s.key in keys]
    if not specs:
        print(f"ERROR: no registry parts match --keys {args.keys!r}")
        return 2

    started = time.time()

    static_failures = static_config_checks()
    if static_failures:
        print("Static config checks FAILED:")
        for f in static_failures:
            print(f"  - {f}")
        return 2 if args.update_golden else 1
    print("Static config checks: PASS (no getattr(cfg,...), no undefined cfg.*, no unused constants)")

    print(f"Building {len(specs)} part(s) via assembly registry...")
    try:
        shapes = build_parts(keys=[s.key for s in specs])
    except Exception as exc:
        print(f"FAIL: build_parts raised: {exc}")
        return 1

    records = {spec.key: shape_record(spec, shapes[spec.key]) for spec in specs}
    failures = []

    # Structural assertions (always).
    for spec in specs:
        rec = records[spec.key]
        if not rec["valid"]:
            failures.append(f"{rec['name']}: INVALID solid")
        if rec["solids"] < 1:
            failures.append(f"{rec['name']}: no solids")
        if rec["volume_mm3"] <= 0:
            failures.append(f"{rec['name']}: non-positive volume {rec['volume_mm3']}")

    if args.update_golden:
        if failures:
            print("REFUSING to update golden; structural failures:")
            for f in failures:
                print(f"  - {f}")
            return 2
        golden = {
            "description": "Golden geometry for tests/check_geometry.py. Regenerate only for intentional geometry changes (--update-golden) and explain the delta in the commit message.",
            "source_commit_at_generation": git_head(),
            "python": platform.python_version(),
            "cadquery": importlib.metadata.version("cadquery"),
            "tolerances": {"volume_rel": args.volume_tol, "bbox_abs_mm": args.bbox_tol},
            "parts": [records[s.key] for s in specs],
        }
        pathlib.Path(args.golden).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(args.golden).write_text(json.dumps(golden, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote golden file: {args.golden} ({len(specs)} parts)")
        return 0

    golden_path = pathlib.Path(args.golden)
    if not golden_path.exists():
        print(f"ERROR: golden file not found: {golden_path}\n"
              "Create it with: python tests/check_geometry.py --update-golden")
        return 2
    golden = json.loads(golden_path.read_text(encoding="utf-8"))
    golden_by_key = {p["key"]: p for p in golden["parts"]}

    print(f"\n{'part':34s} {'valid':6s} {'vol (mm3)':>14s} {'golden vol':>14s} {'delta %':>8s}  bbox")
    for spec in specs:
        rec = records[spec.key]
        gold = golden_by_key.get(spec.key)
        if gold is None:
            failures.append(f"{rec['name']}: missing from golden file")
            print(f"{rec['name']:34s} valid={rec['valid']}  (missing in golden)")
            continue
        delta_pct = (rec["volume_mm3"] - gold["volume_mm3"]) / gold["volume_mm3"] * 100 if gold["volume_mm3"] else 0.0
        bbox_ok = all(
            approx(a, b, args.bbox_tol)
            for a, b in zip(rec["bbox_mm"]["min"] + rec["bbox_mm"]["max"] + rec["bbox_mm"]["lengths"],
                            gold["bbox_mm"]["min"] + gold["bbox_mm"]["max"] + gold["bbox_mm"]["lengths"])
        )
        print(f"{rec['name']:34s} {str(rec['valid']):6s} {rec['volume_mm3']:14.0f} {gold['volume_mm3']:14.0f} {delta_pct:+8.3f}  {'OK' if bbox_ok else 'DIFF'}")
        if abs(delta_pct) / 100 > args.volume_tol:
            failures.append(f"{rec['name']}: volume drift {delta_pct:+.3f}% "
                            f"(tolerance {args.volume_tol * 100:.3f}%)")
        if not bbox_ok:
            failures.append(f"{rec['name']}: bbox drift beyond {args.bbox_tol} mm tolerance")
    extra = set(golden_by_key) - {s.key for s in specs} - (set() if keys else set())
    if extra and keys is None:
        failures.append(f"golden file has unknown part keys: {sorted(extra)}")

    print("\nInterface checks:")
    for label, ok, detail in interface_checks(shapes, args.bbox_tol):
        print(f"  [{'PASS' if ok else 'FAIL'}] {label} — {detail}")
        if not ok:
            failures.append(f"interface: {label} ({detail})")

    elapsed = time.time() - started
    if failures:
        print(f"\nCHECK FAILED ({len(failures)} failure(s), {elapsed:.1f}s):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"\nCHECK PASSED: {len(specs)} part(s) valid, geometry within tolerance, interfaces OK ({elapsed:.1f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
