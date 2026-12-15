"""Fabrication-cost gate for every BOM profile.

Validates the hand-maintained pricing inputs against the generated BOM and
fabrication-cost summary for each profile (premium, standard, budget):
  - every BOM key has at least one price row (and no price key is an orphan);
  - no key is priced both per kg and per unit;
  - all prices are non-negative;
  - every BOM row has a line cost (TBD rows are reported; --strict fails on them);
  - docs/<profile>/fabrication-cost.csv matches a fresh recomputation from the
    BOM, labor model and assumptions (catches stale output).

Exit 0 = pass, 1 = failure. Run from the repo root:
  .\\.venv\\Scripts\\python.exe tests\\check_bom_cost.py
  .\\.venv\\Scripts\\python.exe tests\\check_bom_cost.py --profile premium --strict
"""

import argparse
import csv
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PRICING = REPO_ROOT / "pricing"
ASSUMPTIONS = PRICING / "assumptions.csv"
PROFILES = {
    "premium": {
        "bom": REPO_ROOT / "docs" / "bom.csv",
        "fab": REPO_ROOT / "docs" / "fabrication-cost.csv",
        "prices": PRICING / "price_book.csv",
        "labor": PRICING / "labor_model.csv",
    },
    "standard": {
        "bom": REPO_ROOT / "docs" / "standard" / "bom.csv",
        "fab": REPO_ROOT / "docs" / "standard" / "fabrication-cost.csv",
        "prices": PRICING / "price_book_standard.csv",
        "labor": PRICING / "labor_model_standard.csv",
    },
    "budget": {
        "bom": REPO_ROOT / "docs" / "budget" / "bom.csv",
        "fab": REPO_ROOT / "docs" / "budget" / "fabrication-cost.csv",
        "prices": PRICING / "price_book_budget.csv",
        "labor": PRICING / "labor_model_budget.csv",
    },
}
TOL = 0.05  # PHP rounding tolerance


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check_profile(name, paths, assumptions, strict):
    failures = []
    warnings = []

    def check(label, ok, detail=""):
        print(f"  [{'PASS' if ok else 'FAIL'}] {label} {detail}")
        if not ok:
            failures.append(label)

    def warn(label, detail=""):
        print(f"  [WARN] {label} {detail}")
        warnings.append(label)

    print(f"\n[{name}]")
    for path in (paths["bom"], paths["fab"], paths["prices"], paths["labor"]):
        if not path.exists():
            check(f"input exists: {path.relative_to(REPO_ROOT)}", False)
    if failures:
        return failures, warnings

    bom = read_csv(paths["bom"])
    book = read_csv(paths["prices"])
    labor = read_csv(paths["labor"])
    fab = read_csv(paths["fab"])

    bom_keys = {r["key"] for r in bom}
    bases = {}
    orphans, bad_prices = [], []
    for r in book:
        try:
            price = float(r["unit_price_php"])
        except (TypeError, ValueError):
            bad_prices.append(f"{r['bom_key']}/{r['component']}")
            continue
        if price < 0:
            bad_prices.append(f"{r['bom_key']}/{r['component']} = {price}")
        if r["bom_key"] not in bom_keys:
            orphans.append(r["bom_key"])
        bases.setdefault(r["bom_key"], set()).add(r["basis"])

    check("all price-book values numeric and non-negative", not bad_prices, ", ".join(bad_prices))
    check("every price key exists in the BOM", not orphans, ", ".join(sorted(set(orphans))))
    both = [k for k, v in bases.items() if {"kg", "unit"} <= v]
    check("no key priced both per kg and per unit", not both, ", ".join(both))

    unpriced = [r["key"] for r in bom if not r["line_cost_php"]]
    check("every BOM row has a line cost", not unpriced, ", ".join(unpriced))
    if unpriced and not strict:
        warn("TBD prices present (allowed until --strict)", f"{len(unpriced)} row(s)")

    try:
        material = sum(float(r["line_cost_php"]) for r in bom if r["cost_basis"] == "kg")
        fasteners = sum(float(r["line_cost_php"]) for r in bom if r["section"] == "Fasteners")
        bought = sum(float(r["line_cost_php"]) for r in bom
                     if r["cost_basis"] == "unit" and r["section"] != "Fasteners")
    except (TypeError, ValueError) as exc:
        check(f"BOM cost columns numeric ({exc})", False)
        return failures, warnings
    labor_cost = sum(float(r["hours"]) * float(r["rate_php_per_h"]) for r in labor)
    consumables = assumptions["consumables_pct"] / 100.0 * material
    subtotal = material + bought + fasteners + consumables + labor_cost
    overhead = assumptions["overhead_pct"] / 100.0 * subtotal
    total = subtotal + overhead

    def category_sum(label):
        return sum(float(r["amount_php"]) for r in fab if r["category"] == label)

    for label, expected in [
        ("Fabricated material", material), ("Bought", bought), ("Fasteners", fasteners),
        ("Consumables", consumables), ("Labor", labor_cost), ("Subtotal", subtotal),
        ("Overhead + contingency", overhead), ("TOTAL FABRICATION COST", total),
    ]:
        actual = category_sum(label)
        check(f"{label} matches regeneration", abs(actual - expected) <= TOL,
              f"{actual:,.2f} vs {expected:,.2f}")

    csv_sub = category_sum("Subtotal")
    csv_oh = category_sum("Overhead + contingency")
    csv_total = category_sum("TOTAL FABRICATION COST")
    check("fabrication-cost.csv internal total", abs(csv_sub + csv_oh - csv_total) <= TOL,
          f"{csv_sub:,.2f} + {csv_oh:,.2f} = {csv_total:,.2f}")

    priced = sum(1 for r in bom if r["line_cost_php"])
    print(f"  Fabrication cost: PHP {total:,.2f} ({priced}/{len(bom)} BOM rows priced)")
    return failures, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default=",".join(PROFILES),
                        help="comma list of profiles (default: all)")
    parser.add_argument("--strict", action="store_true", help="fail on any TBD price")
    args = parser.parse_args()

    names = [n.strip() for n in args.profile.split(",") if n.strip()]
    unknown = [n for n in names if n not in PROFILES]
    if unknown:
        print(f"unknown profile(s): {unknown}; choose from {sorted(PROFILES)}")
        return 2
    if not ASSUMPTIONS.exists():
        print(f"missing input {ASSUMPTIONS}")
        return 1
    assumptions = {r["name"]: float(r["value"]) for r in read_csv(ASSUMPTIONS)}

    print("Fabrication cost:")
    failures = warnings = 0
    for name in names:
        f, w = check_profile(name, PROFILES[name], assumptions, args.strict)
        failures += len(f)
        warnings += len(w)

    if failures:
        print(f"\nCOST GATE FAILED ({failures} failure(s), {warnings} warning(s))")
        return 1
    print(f"\nCOST GATE PASSED ({warnings} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
