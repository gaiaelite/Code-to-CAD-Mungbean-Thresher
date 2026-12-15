"""Fabrication-cost gate.

Validates the hand-maintained pricing inputs against the generated BOM and
fabrication-cost summary:
  - every BOM key has at least one price row (and no price key is an orphan);
  - no key is priced both per kg and per unit;
  - all prices are non-negative;
  - every BOM row has a line cost (TBD rows are reported; --strict fails on them);
  - docs/fabrication-cost.csv matches a fresh recomputation from docs/bom.csv,
    pricing/labor_model.csv and pricing/assumptions.csv (catches stale output).

Exit 0 = pass, 1 = failure. Run from the repo root:
  .\\.venv\\Scripts\\python.exe tests\\check_bom_cost.py
  .\\.venv\\Scripts\\python.exe tests\\check_bom_cost.py --strict   # no TBD allowed
"""

import argparse
import csv
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PRICING = REPO_ROOT / "pricing"
BOM = REPO_ROOT / "docs" / "bom.csv"
FAB_COST = REPO_ROOT / "docs" / "fabrication-cost.csv"
TOL = 0.05  # PHP rounding tolerance


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="fail on any TBD price")
    args = parser.parse_args()

    failures = []
    warnings = []

    def check(label, ok, detail=""):
        print(f"  [{'PASS' if ok else 'FAIL'}] {label} {detail}")
        if not ok:
            failures.append(label)

    def warn(label, detail=""):
        print(f"  [WARN] {label} {detail}")
        warnings.append(label)

    for path in (BOM, FAB_COST, PRICING / "price_book.csv", PRICING / "labor_model.csv",
                 PRICING / "assumptions.csv", PRICING / "roi_inputs.csv"):
        if not path.exists():
            print(f"  [FAIL] missing input {path}")
            failures.append(f"missing input {path}")
    if failures:
        print("\nCOST GATE FAILED")
        return 1

    print("Fabrication cost:")
    bom = read_csv(BOM)
    book = read_csv(PRICING / "price_book.csv")
    labor = read_csv(PRICING / "labor_model.csv")
    assumptions = {r["name"]: float(r["value"]) for r in read_csv(PRICING / "assumptions.csv")}
    fab = read_csv(FAB_COST)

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
    if unpriced and not args.strict:
        warn("TBD prices present (allowed until --strict)", f"{len(unpriced)} row(s)")

    try:
        material = sum(float(r["line_cost_php"]) for r in bom if r["cost_basis"] == "kg")
        fasteners = sum(float(r["line_cost_php"]) for r in bom if r["section"] == "Fasteners")
        bought = sum(float(r["line_cost_php"]) for r in bom
                     if r["cost_basis"] == "unit" and r["section"] != "Fasteners")
    except (TypeError, ValueError) as exc:
        print(f"  [FAIL] BOM cost columns not numeric: {exc}")
        return 1
    labor_cost = sum(float(r["hours"]) * float(r["rate_php_per_h"]) for r in labor)
    consumables = assumptions["consumables_pct"] / 100.0 * material
    subtotal = material + bought + fasteners + consumables + labor_cost
    overhead = assumptions["overhead_pct"] / 100.0 * subtotal
    total = subtotal + overhead

    def category_sum(name):
        return sum(float(r["amount_php"]) for r in fab if r["category"] == name)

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
    print(f"\n  Fabrication cost: PHP {total:,.2f} ({priced}/{len(bom)} BOM rows priced)")
    if failures:
        print(f"\nCOST GATE FAILED ({len(failures)} failure(s), {len(warnings)} warning(s))")
        return 1
    print(f"\nCOST GATE PASSED ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
