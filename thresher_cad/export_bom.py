"""Generate the fabrication BOM from the golden geometry + config.

Outputs docs/bom.md, docs/bom.csv and docs/fabrication-cost.csv for the MAIN
ELECTRIC-MOTOR assembly only. Volumes/solids come from
tests/golden_geometry.json (gate-verified, so the BOM cannot drift from the
geometry the gate checks); dimensions/thicknesses come from config.py.
Pedal/engine prime-mover prototypes are incubated in
prototypes/phase2_variants/ (Phase 2 testing) and are intentionally NOT
listed here.

Costs come from hand-maintained inputs in pricing/ (never from the CAD):
  - pricing/price_book.csv   material PHP/kg or unit prices, one or more rows
                             per BOM key (component prices sum per unit)
  - pricing/labor_model.csv  hours x hourly rate per trade
  - pricing/assumptions.csv  consumables/overhead percentages
A BOM row with no price stays TBD (blank in CSV) - prices are never guessed.
pricing/roi_inputs.csv is reserved for the future ROI calculation.

Masses: mild steel 7850 kg/m3, cast iron 7200, rubber 1200.
Bought-unit envelope solids (motor, blower) are not density-multiplied -
their catalogue/placeholder masses are noted instead.
"""

import argparse
import csv
import json
import math
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import config as cfg  # noqa: E402
from assembly import PART_SPECS  # noqa: E402
from budget_profile import BUDGET_EXCLUDE_BOM, BUDGET_MOTOR_KW, BUDGET_PART_TEXT  # noqa: E402

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = REPO_ROOT / "tests" / "golden_geometry.json"
PRICING_DIR = REPO_ROOT / "pricing"
PRICE_BOOK = PRICING_DIR / "price_book.csv"
LABOR_MODEL = PRICING_DIR / "labor_model.csv"
ASSUMPTIONS = PRICING_DIR / "assumptions.csv"

STEEL = 7.85e-6      # kg per mm3
CAST_IRON = 7.20e-6
RUBBER = 1.20e-6

# Bought items keep a modeled mass but are not "Fabricated" in the BOM listing.
BOUGHT_KEYS = {"shaft_seals", "flange_bearings", "pulley", "v_belt", "blower",
               "motor_unit", "trailer_wheels", "control_enclosure"}


def belt_pitch_length(cy1, cz1, r1, cy2, cz2, r2):
    """Open-belt pitch length between two pulleys (centres in Y/Z)."""
    c = math.hypot(cy2 - cy1, cz2 - cz1)
    alpha = math.asin((r1 - r2) / c)
    return 2 * c * math.cos(alpha) + math.pi * (r1 + r2) + 2 * alpha * (r1 - r2)


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_price_book(path=PRICE_BOOK):
    """{bom_key: {"kg": [prices], "unit": [prices], "source": [labels]}}."""
    book = {}
    for r in _read_csv(path):
        entry = book.setdefault(r["bom_key"], {"kg": [], "unit": [], "source": []})
        entry[r["basis"]].append(float(r["unit_price_php"]))
        if r.get("source"):
            entry["source"].append(r["source"])
    for key, entry in book.items():
        if entry["kg"] and entry["unit"]:
            raise ValueError(f"price_book: {key} has both kg and unit prices")
    return book


def load_labor(path=LABOR_MODEL):
    rows = []
    for r in _read_csv(path):
        hours, rate = float(r["hours"]), float(r["rate_php_per_h"])
        rows.append({"trade": r["trade"], "hours": hours, "rate": rate, "cost": hours * rate})
    return rows


def load_assumptions():
    return {r["name"]: float(r["value"]) for r in _read_csv(ASSUMPTIONS)}


def _apply_cost(row, book):
    """Fill cost_basis/unit_price_php/line_cost_php/price_source from the price book."""
    entry = book.get(row["key"])
    row["cost_basis"] = ""
    row["unit_price_php"] = None
    row["line_cost_php"] = None
    row["price_source"] = "MISSING PRICE" if entry is None else "; ".join(entry["source"])
    if entry is None:
        return
    if entry["kg"]:
        if row["total_mass_kg"] is None:
            raise ValueError(f"price_book: {row['key']} is priced per kg but has no mass")
        rate = sum(entry["kg"])
        row["cost_basis"] = "kg"
        row["unit_price_php"] = rate
        row["line_cost_php"] = row["total_mass_kg"] * rate
    else:
        rate = sum(entry["unit"])
        row["cost_basis"] = "unit"
        row["unit_price_php"] = rate
        row["line_cost_php"] = row["qty"] * rate


def part_rows(golden_by_key, book, text_overrides=None):
    """Fabricated/bought rows for the 25 registry parts, in registry order.

    text_overrides: optional {key: {"stock": ..., "notes": ...}} for profiles
    whose wording differs from the premium description."""
    text_overrides = text_overrides or {}
    angle_area = 2 * cfg.ANGLE_LEG * cfg.ANGLE_THICK - cfg.ANGLE_THICK ** 2  # 475 mm2
    frame_vol = golden_by_key["frame"]["volume_mm3"]
    angle_len_m = frame_vol / angle_area / 1000.0
    spike_count = golden_by_key["spiked_shaft"]["solids"] - 1  # minus the shaft itself

    # key -> (material, stock/spec, qty, density-or-fixed-kg-per-unit, finish, notes)
    spec = {
        "frame": ("Mild steel", f"Angle bar {cfg.ANGLE_LEG:.0f}x{cfg.ANGLE_LEG:.0f}x{cfg.ANGLE_THICK:.0f}, "
                  f"~{angle_len_m:.1f} m total (volume/section estimate, +cutting allowance)",
                  1, STEEL, "Primer + paint", "Welded; includes motor/cyclone support legs and blower rails"),
        "surface_top": ("Mild steel", f"Plate {cfg.TOP_THICK:.0f} mm, 1000x750 blank, 500x500 cutout (DXF available)",
                        1, STEEL, "Paint top, bare cutout edges", "34x M6 holes (26 flange + 8 funnel); consider edge stiffening at 6 mm"),
        "drum": ("Mild steel", f"Shell sheet {cfg.CYL_WALL:.0f} mm rolled Ø{cfg.CYL_DIA:.0f}x{cfg.CYL_LEN:.0f} "
                   "perforated (DXF flat patterns available) + square chute panels + welded end rings Ø540/480x6",
                 1, STEEL, "Bare/oiled inside, paint outside", "CAD Ø0.5 mesh is nominal visual only; fabrication perforation is the DXF pattern (Ø6 pitch10 staggered, chute opening skipped) - confirm with bean sample before batch"),
        "end_covers": ("Mild steel", f"Plate {cfg.COVER_THICK:.0f} mm Ø{cfg.END_RING_OD:.0f} + welded Ø{cfg.COVER_BOSS_OD:.0f} boss (DXF available)",
                       2, STEEL, "Paint", "Ø68 x 8 seal pocket + Ø55 through-bore machined after welding (pilot boss first), 8x Ø9 on PCD510"),
        "shaft_seals": ("NBR / steel case", "Standard rotary shaft seal 50x68x8 (bought)",
                        2, RUBBER, "-", "Steel-cased seal in Ø68 x 8 pocket, Ø55 through-bore behind"),
        "flange_bearings": ("Cast iron housing, chrome steel insert", "UCF210 square-flange unit, 50 mm bore (bought)",
                            2, 2.5, "-", "Catalogue mass ~2.5 kg each; M14 mounting bolts in Ø16 holes"),
        "spiked_shaft": ("EN8/MS shaft + MS spikes",
                         f"Shaft Ø{cfg.SHAFT_DIA:.0f}x{cfg.SHAFT_LEN:.0f} + {spike_count}x Ø{cfg.SPIKE_DIA:.0f}x{cfg.SPIKE_LEN:.0f} spikes",
                         1, STEEL, "Shaft machined, spikes welded", "6 rows, staggered"),
        "pulley": ("Cast iron / steel", f"Driven pulley Ø{cfg.PULLEY_OD:.0f}x{cfg.PULLEY_THICK:.0f} with belt groove (bought/machined)",
                   1, CAST_IRON, "Paint", "Ø50 bore on shaft stub"),
        "funnel": ("Mild steel", f"Sheet {cfg.FUNNEL_THICK:.0f} mm frustum 500->700 + 600x600x3 base flange",
                   1, STEEL, "Paint outside", "4 trapezoid panels; base flange bolted 8x M6"),
        "exit_funnel": ("Mild steel", f"Sheet {cfg.EXIT_CHUTE_THICK:.0f} mm tapered chute + top/bottom flange rings + baffles",
                        1, STEEL, "Paint outside", "Bolted at top (26x M6) and bottom (8x M6) flanges"),
        "external_walls": ("Mild steel", f"Sheet {cfg.WALL_PANEL_THICK:.0f} mm panels 1000x500 / 750x500 + flange rings + bearing plates",
                           1, STEEL, "Paint", "Reinforcement plates 200x200x10 qty 2 included in mass"),
        "aspirator_hood": ("Mild steel", f"Sheet {cfg.ASPIRATOR_THICK:.0f} mm hood + transition + Ø200 collar + screen rails",
                           1, STEEL, "Paint", "Top flange bolted 8x M6 to exit chute"),
        "winnowing_screen": ("Mild steel frame + perforated sheet",
                             f"Frame bars 30x{cfg.SCREEN_MESH_THICK:.0f} + mesh sheet Ø{cfg.SCREEN_HOLE_DIA:.0f} holes pitch {cfg.SCREEN_HOLE_PITCH:.0f}",
                             1, STEEL, "Bare (product contact)", "Static inclined panel; Ø6 aperture per research (beans 3-5mm, pre-screen 6-7mm convention) - confirm with sample before batch cutting"),
        "cyclone": ("Mild steel", f"Sheet {cfg.CYCLONE_WALL_THICK:.0f} mm: Ø{cfg.CYCLONE_OD:.0f} cylinder + cone + spout + vortex flange",
                    1, STEEL, "Paint", "Welded body; vortex flange bolted 6x M8 to blower"),
        "blower": ("Bought fan unit (envelope modeled)", "Ø200 suction blower + motor, 440x380 base plate (plate mass in volume)",
                   1, None, "-", "Envelope only - select actual fan/motor unit at purchase (mass TBD)"),
        "motor_bracket": ("Mild steel", "Angle bar + slotted base plate assembly (in frame-style construction)",
                          1, STEEL, "Paint", "Motor slides in slots for belt tensioning"),
        "motor_unit": ("Bought electric motor (envelope modeled)",
                        f"2 HP ({cfg.MOTOR_POWER_KW:.1f} kW) inverter-duty 3-ph squirrel-cage motor, 4-pole, "
                        f"220/380-400 V + Ø{cfg.DRIVE_PULLEY_OD:.0f} drive pulley",
                        1, None, "-",
                        f"VFD 35-60 Hz -> motor ~{cfg.MOTOR_RPM * 35 / 60:.0f}-{cfg.MOTOR_RPM:.0f} rpm -> drum "
                        f"~{cfg.DRUM_RPM * 35 / 60:.0f}-{cfg.DRUM_RPM:.0f} rpm "
                        f"(target {cfg.DRUM_TARGET_RPM:.0f} rpm per TB17 at 60 Hz; drive ratio {cfg.DRIVE_RATIO:.0f}:1; "
                        f"35 Hz floor is the soft-start/jog setting). At {cfg.MOTOR_RPM_FULL_LOAD:.0f} rpm full load "
                        f"the drum turns {cfg.MOTOR_RPM_FULL_LOAD / cfg.DRIVE_RATIO:.1f} rpm. "
                        "Pulley in envelope volume, not massed"),
        "carriage_subframe": ("Mild steel", "50x50x5 angle subframe + Ø50 solid axle + stub spindles + coupler plate/socket",
                              1, STEEL, "Paint", "Bearer rails bolted to frame bottom beams (4x M12 saddle bolts + spacers); 50mm ball coupler at Y=-650"),
        "trailer_wheels": ("Rubber tyre, steel rim/hub", "Ø610 (13 in) 6.00-13 tire-and-rim, 4-stud hub (bought)",
                           2, None, "-", "Envelope modeled; select >=350kg/wheel rating at purchase, mass TBD"),
        "jack_stands": ("Mild steel", "2 in / 1-1/4 in BI pipe screw jacks + Ø20 trapezoidal (Tr20x4) Acme rod (fabricated in-house)",
                        4, STEEL, "Paint", "Parked position modeled (feet at ground Z=-350); raise before towing; Acme rod/nut in Hardware rows"),
        "v_belt": ("Rubber/fabric V-belt", f"SPZ section ({cfg.V_BELT_WIDTH:.1f} mm top width)", 1, RUBBER, "-",
                   f"Pitch length ~{belt_pitch_length(cfg.W/2, cfg.CYL_CENTER_Z, cfg.PULLEY_OD/2, cfg.MOTOR_CENTER_Y, cfg.MOTOR_SHAFT_Z, cfg.DRIVE_PULLEY_OD/2):.0f} mm (computed; standard SPZ 1450)"),
        "belt_guard": ("Mild steel", "25x25x3 angle frame + expanded-mesh faces (aperture <=12 mm, S1) + removable solid service panel 4 mm (motor cutout)",
                       1, STEEL, "Safety yellow / paint",
                       "CAD lattice is nominal (pitch 48); fabricate mesh <=12 mm aperture. Bolted (6x M6 panel + skid fixings) to motor baseplate; open machine side clears UCF210"),
        "shaft_end_guard": ("Mild steel", "3 mm rolled cup Ø120 + mounting flange ring (plate)",
                            1, STEEL, "Safety yellow / paint",
                            "Encloses left shaft stub (ends X-125); ring bolts to bearing flange face, 4x M8 holes"),
        "feed_throat_grate": ("Mild steel", "Bar grate: 6x6 bars at 6 mm clear gap (G3) in 25 mm frame",
                              1, STEEL, "Bare / galvanised (feed contact)",
                              "Bolted inside funnel throat above deck cutout; pods pass 6 mm slots, hands/tools blocked - confirm pod sample passes before batch"),
        "control_enclosure": ("Bought enclosure + devices (envelope modeled)",
                              "IP54/55 ventilated cabinet + 1.5-2.2 kW VFD, EMI filter, potentiometer, E-stop, glands; local motor disconnect box",
                              1, None, "IP54+ dust-rated enclosure",
                              "Envelope only - internals (VFD, isolator, blower starter, interlock blower-before-drum), ratings and cables selected at installation; mass TBD"),
    }

    rows = []
    for spec_entry in PART_SPECS:
        key = spec_entry.key
        material, stock, qty, density, finish, notes = spec[key]
        override = text_overrides.get(key, {})
        stock = override.get("stock", stock)
        notes = override.get("notes", notes)
        vol = golden_by_key[key]["volume_mm3"]
        if density is None:
            unit_mass = None
        elif density > 1:  # fixed kg per unit (bought bearings)
            unit_mass = density
        else:
            unit_mass = vol / qty * density
        row = {
            "key": key,
            "section": "Bought" if key in BOUGHT_KEYS else "Fabricated",
            "item": spec_entry.name,
            "qty": qty,
            "material": material,
            "stock_or_spec": stock if stock else "V-belt (see notes)",
            "unit_mass_kg": unit_mass,
            "total_mass_kg": (unit_mass * qty) if unit_mass is not None else None,
            "finish": finish,
            "notes": notes,
        }
        _apply_cost(row, book)
        rows.append(row)
    return rows


def fastener_rows(book, budget=False):
    def row(key, item, qty, spec, notes):
        r = {"key": key, "section": "Fasteners", "item": item, "qty": qty, "material": "Steel, zinc-plated",
             "stock_or_spec": spec, "unit_mass_kg": None, "total_mass_kg": None,
             "finish": "-", "notes": notes}
        _apply_cost(r, book)
        return r

    flange_holes = 26  # per 1000x750 joint (cq_helpers.rect_flange_bolt_positions)
    rows = [
        row("fastener_m6", "M6 hex bolt + nut + washer sets", flange_holes * 2 + 8 + 8 + 4 + 14,
            "ISO coarse M6", "Walls-exit 26 + walls-deck 26 + funnel-deck 8 + hood-exit 8 + screen 4 + guards/grate/enclosure 14"),
        row("fastener_m8", "M8 hex bolt + nut + washer sets", 8 * 2 + 6 + (0 if budget else 4),
            "ISO coarse M8 (Ø9 clearance holes modeled)",
            "End covers 8x2 + vortex flange 6" + ("" if budget else " + blower-to-rails 4")),
        row("fastener_m14", "M14 hex bolt + nut + washer sets", 4 * 2,
            "ISO coarse M14 (Ø16 holes in UCF210 flanges)", "Flange-bearing mounting through wall + reinforcement plate"),
    ]
    if not budget:
        rows.insert(2, row("fastener_m12", "M12 hex bolt + nut + washer sets (+spacer sleeves)", 4,
                           "ISO coarse M12 (Ø13 clearance holes modeled)",
                           "Carriage saddle joints rail-to-frame through angle legs"))
    return rows


def cost_summary(rows, assumptions, labor):
    """Return (summary_rows, totals) for the fabrication cost."""
    material_by_rate = {}
    bought, fasteners = [], []
    for r in rows:
        if r["line_cost_php"] is None:
            continue
        if r["cost_basis"] == "kg":
            material_by_rate[r["unit_price_php"]] = (
                material_by_rate.get(r["unit_price_php"], 0.0) + r["total_mass_kg"])
        elif r["section"] == "Fasteners":
            fasteners.append(r)
        else:
            bought.append(r)

    lines = []
    for rate, mass in sorted(material_by_rate.items()):
        lines.append({"category": "Fabricated material", "item": "Mild steel", "basis": "kg",
                      "qty": mass, "unit_price_php": rate, "amount_php": mass * rate})
    material = sum(x["amount_php"] for x in lines)
    for r in bought:
        lines.append({"category": "Bought", "item": r["item"], "basis": "unit", "qty": r["qty"],
                      "unit_price_php": r["unit_price_php"], "amount_php": r["line_cost_php"]})
    bought_total = sum(r["line_cost_php"] for r in bought)
    for r in fasteners:
        lines.append({"category": "Fasteners", "item": r["item"], "basis": "set", "qty": r["qty"],
                      "unit_price_php": r["unit_price_php"], "amount_php": r["line_cost_php"]})
    fastener_total = sum(r["line_cost_php"] for r in fasteners)

    consumables = assumptions["consumables_pct"] / 100.0 * material
    lines.append({"category": "Consumables", "item": f"{assumptions['consumables_pct']:.0f}% of fabricated material",
                  "basis": "", "qty": None, "unit_price_php": None, "amount_php": consumables})
    labor_total = 0.0
    for entry in labor:
        labor_total += entry["cost"]
        lines.append({"category": "Labor", "item": entry["trade"], "basis": "hour", "qty": entry["hours"],
                      "unit_price_php": entry["rate"], "amount_php": entry["cost"]})

    subtotal = material + bought_total + fastener_total + consumables + labor_total
    overhead = assumptions["overhead_pct"] / 100.0 * subtotal
    lines.append({"category": "Subtotal", "item": "", "basis": "", "qty": None,
                  "unit_price_php": None, "amount_php": subtotal})
    lines.append({"category": "Overhead + contingency", "item": f"{assumptions['overhead_pct']:.0f}%",
                  "basis": "", "qty": None, "unit_price_php": None, "amount_php": overhead})
    lines.append({"category": "TOTAL FABRICATION COST", "item": "", "basis": "", "qty": None,
                  "unit_price_php": None, "amount_php": subtotal + overhead})
    totals = {"material": material, "bought": bought_total, "fasteners": fastener_total,
              "consumables": consumables, "labor": labor_total, "subtotal": subtotal,
              "overhead": overhead, "total": subtotal + overhead}
    return lines, totals


def hardware_rows(book, include_shaker=False, motor_kw=None):
    """Explicit hardware/electrical lines: keys, Acme rods, power cables.

    Cable sizes come from the motor rating at 230 V
    (FLC = P / (V x pf x eff)); re-check when the motor is selected.
    include_shaker adds the budget shaker linkage hardware.
    """
    motor_kw = cfg.MOTOR_POWER_KW if motor_kw is None else motor_kw
    flc_a = motor_kw * 1000.0 / (230.0 * 0.85 * 0.85)  # single-phase 230 V

    def row(key, item, qty, material, spec, notes):
        r = {"key": key, "section": "Hardware", "item": item, "qty": qty, "material": material,
             "stock_or_spec": spec, "unit_mass_kg": None, "total_mass_kg": None,
             "finish": "-", "notes": notes}
        _apply_cost(r, book)
        return r

    rows = [
        row("hw_key_drum", "Keystock 14x9x40 (Ø50 shaft)", 1, "AISI 1045 keystock",
            "14 x 9 mm, 40 mm long", "Driven pulley hub keyway modeled; shaft keyseat machined at fit-up"),
        row("hw_key_motor", "Keystock 8x7x25 (Ø28 motor shaft)", 1, "AISI 1045 keystock",
            "8 x 7 mm, 25 mm long", "Drive pulley hub keyway modeled; shaft keyseat machined at fit-up"),
        row("hw_acme_rod", "Ø20 trapezoidal (Tr20x4) Acme rod + nut", 4, "Steel, zinc-plated",
            "Tr20x4, 400 mm rod + nut per jack", "For the 4 fabricated jack stands"),
        row("hw_cable_input", "Power cable 3Cx4 mm² + 20 A plug", 1, "Flexible copper cable",
            "3C x 4 mm², 5 m + plug", "Control-enclosure supply (both motors + VFD)"),
        row("hw_cable_vfd", "VFD-to-drum-motor cable 3Cx2.5 mm² shielded + glands", 1, "Shielded copper cable",
            "3C x 2.5 mm², 3 m + 2 glands", f"Single drum-motor feed from the VFD output, FLC ~{flc_a:.1f} A at {motor_kw * 1000 / 746:.0f} HP/230 V"),
        row("hw_cable_blower", "Blower cable 3Cx1.5 mm²", 1, "Flexible copper cable",
            "3C x 1.5 mm², 3 m + glands", "Blower motor feed (1 HP)"),
    ]
    if include_shaker:
        rows.append(row("hw_rod_ends", "M10 rod ends", 4, "Steel rod ends",
                        "M10, 4 pcs", "Rocker and push-rod joints (budget shaker)"))
        rows.append(row("hw_cam_bearing", "Cam-follower bearing", 1, "Sealed roller bearing",
                        "Ø22 roller", "Cam pin follower (budget shaker)"))
        rows.append(row("hw_return_spring", "Return spring", 1, "Spring steel",
                        "Ø20 OD compression spring", "Holds the follower against the cam (budget shaker)"))
    return rows


def _rel(path):
    """Repo-relative POSIX path for display, or the path itself if outside."""
    p = pathlib.Path(path).resolve()
    try:
        return p.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def main():
    parser = argparse.ArgumentParser(description="Generate the BOM and fabrication cost.")
    parser.add_argument("--profile", choices=["premium", "standard", "budget"], default="premium",
                        help="premium = docs/bom.* (tag premium-v1); standard = docs/standard/* (PHP 70k); budget = docs/budget/* (PHP 40k)")
    parser.add_argument("--prices", default=None, help="price-book CSV (default: pricing/price_book.csv)")
    parser.add_argument("--labor", default=None, help="labor-model CSV (default: pricing/labor_model.csv)")
    parser.add_argument("--out-dir", default=None, help="output directory (default: docs/)")
    parser.add_argument("--exclude", default=None, help="comma-separated BOM keys to leave out")
    parser.add_argument("--title", default=None, help="Markdown title")
    args = parser.parse_args()
    budget = args.profile == "budget"
    defaults = {
        "premium": {"prices": PRICE_BOOK, "labor": LABOR_MODEL, "out": REPO_ROOT / "docs",
                    "exclude": "", "title": "Bill of Materials — Mungbean Thresher (Phase 7)"},
        "standard": {"prices": PRICING_DIR / "price_book_standard.csv",
                     "labor": PRICING_DIR / "labor_model_standard.csv",
                     "out": REPO_ROOT / "docs" / "standard", "exclude": "",
                     "title": "Standard Prototype BOM (PHP 70k ceiling)"},
        "budget": {"prices": PRICING_DIR / "price_book_budget.csv",
                   "labor": PRICING_DIR / "labor_model_budget.csv",
                   "out": REPO_ROOT / "docs" / "budget", "exclude": ",".join(BUDGET_EXCLUDE_BOM),
                   "title": "Budget Prototype BOM (PHP 40k)"},
    }[args.profile]
    args.prices = args.prices or str(defaults["prices"])
    args.labor = args.labor or str(defaults["labor"])
    args.out_dir = args.out_dir or str(defaults["out"])
    args.exclude = args.exclude if args.exclude is not None else defaults["exclude"]
    args.title = args.title or defaults["title"]
    excluded = {k.strip() for k in args.exclude.split(",") if k.strip()}

    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    golden_by_key = {p["key"]: p for p in golden["parts"]}
    if budget:
        from budget_profile import budget_volume_overrides

        for key, volume in budget_volume_overrides().items():
            golden_by_key[key] = {**golden_by_key[key], "volume_mm3": volume}
    book = load_price_book(pathlib.Path(args.prices))
    labor = load_labor(pathlib.Path(args.labor))
    assumptions = load_assumptions()
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        commit = "unknown"

    rows = [r for r in part_rows(golden_by_key, book, BUDGET_PART_TEXT if budget else None)
            + fastener_rows(book, budget=budget)
            + hardware_rows(book, include_shaker=budget, motor_kw=BUDGET_MOTOR_KW if budget else None)
            if r["key"] not in excluded]  # main electric-motor assembly only
    priced = sum(1 for r in rows if r["line_cost_php"] is not None)
    if priced == 0:
        print(f"WARNING: no BOM row is priced - check {args.prices}", file=sys.stderr)

    docs_dir = pathlib.Path(args.out_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)
    csv_path = docs_dir / "bom.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["key", "section", "item", "qty", "material", "stock_or_spec",
                           "unit_mass_kg", "total_mass_kg", "finish", "notes",
                           "cost_basis", "unit_price_php", "line_cost_php", "price_source"]
        )
        writer.writeheader()
        for r in rows:
            writer.writerow({k: ("" if r[k] is None else (round(r[k], 3) if isinstance(r[k], float) else r[k]))
                             for k in writer.fieldnames})

    summary, totals = cost_summary(rows, assumptions, labor)
    fab_path = docs_dir / "fabrication-cost.csv"
    with open(fab_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["category", "item", "basis", "qty", "unit_price_php", "amount_php"])
        for line in summary:
            qty = "" if line["qty"] is None else (f"{line['qty']:.2f}" if isinstance(line["qty"], float) else line["qty"])
            unit = "" if line["unit_price_php"] is None else f"{line['unit_price_php']:.2f}"
            writer.writerow([line["category"], line["item"], line["basis"], qty, unit, f"{line['amount_php']:.2f}"])

    md_path = docs_dir / "bom.md"
    excluded_note = (f"**Excluded from this profile:** {', '.join(sorted(excluded))}." if excluded else None)
    lines = [
        f"# {args.title}",
        "",
        f"Generated by `thresher_cad/export_bom.py` from `tests/golden_geometry.json` "
        f"(source commit `{commit}` at generation) + `config.py`. Regenerate after any "
        "intentional geometry change (golden update) — do not hand-edit.",
        "",
        "**Scope: main electric-motor assembly only** (25 registry parts + fasteners). "
        "Pedal/engine prime-mover prototypes are incubated for Phase 2 prototype "
        "testing in `prototypes/phase2_variants/` and are not included in this BOM.",
        "",
        *([excluded_note, ""] if excluded_note else []),
        "Masses: mild steel 7850 kg/m³, cast iron 7200, rubber 1200, "
        "from modeled material volumes. Bought-unit envelopes (motor, blower) "
        "are **not** density-multiplied — see notes. All dimensions mm unless noted.",
        "",
        f"Costs: from `{_rel(args.prices)}`, `{_rel(args.labor)}` and "
        f"`{_rel(ASSUMPTIONS)}` (hand-maintained, PHP). Unpriced rows show TBD. "
        f"Summary in `{_rel(docs_dir / 'fabrication-cost.csv')}`.",
        "",
    ]
    sections = []
    for r in rows:
        if r["section"] not in sections:
            sections.append(r["section"])
    for section in sections:
        lines.append(f"## {section}")
        lines.append("")
        lines.append("| Item | Qty | Material | Stock / spec | Unit mass (kg) | Total (kg) | Unit price (₱) | Cost (₱) | Finish | Notes |")
        lines.append("|---|---:|---|---|---:|---:|---:|---:|---|---|")
        for r in rows:
            if r["section"] != section:
                continue
            unit = "-" if r["unit_mass_kg"] is None else f"{r['unit_mass_kg']:.2f}"
            total = "-" if r["total_mass_kg"] is None else f"{r['total_mass_kg']:.2f}"
            price = "TBD" if r["unit_price_php"] is None else f"{r['unit_price_php']:,.2f}"
            cost = "TBD" if r["line_cost_php"] is None else f"{r['line_cost_php']:,.2f}"
            stock = (r["stock_or_spec"] or "").replace("|", "/")
            notes = (r["notes"] or "").replace("|", "/")
            lines.append(f"| {r['item']} | {r['qty']} | {r['material']} | {stock} | {unit} | {total} | {price} | {cost} | {r['finish']} | {notes} |")
        lines.append("")

    lines.append("## Fabrication cost")
    lines.append("")
    lines.append("| Category | Amount (₱) |")
    lines.append("|---|---:|")
    for label, value in [("Fabricated material", totals["material"]), ("Bought items", totals["bought"]),
                         ("Fasteners", totals["fasteners"]), ("Consumables", totals["consumables"]),
                         ("Labor", totals["labor"]), ("Subtotal", totals["subtotal"]),
                         ("Overhead + contingency", totals["overhead"]),
                         ("**TOTAL**", totals["total"])]:
        lines.append(f"| {label} | {value:,.2f} |")
    lines.append("")
    lines.append(f"Line-by-line breakdown: `docs/fabrication-cost.csv` "
                 f"({priced}/{len(rows)} BOM rows priced). ROI inputs are prepared in "
                 "`pricing/roi_inputs.csv` for a later step.")
    lines.append("")
    lines.append("## Notes")
    lines.append("")
    fabricated = sum(r["total_mass_kg"] for r in rows
                     if r["section"] == "Fabricated" and r["total_mass_kg"] is not None)
    lines.append(f"- Fabricated massed items total ≈ **{fabricated:.1f} kg** "
                 "(excludes motor/blower bought-unit masses, marked TBD).")
    lines.append("- Frame angle-bar figure is a volume/section estimate — confirm against "
                 "the frame cut list before batch cutting (add cutting allowance + welds).")
    lines.append("- Drum mesh holes (Ø0.5 in CAD) are nominal for visual/perforation effect; "
                 "confirm the purchased perforated sheet / punching spec (Phase 7 drum flat-pattern decision).")
    lines.append("- Winnowing-screen Ø6 aperture is a research starting point for 3–5 mm mung "
                 "beans — confirm with a test sample before cutting the mesh sheet.")
    lines.append("- Fastener counts are sets (bolt + nut + washer) from modeled hole patterns.")
    lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {csv_path} ({len(rows)} rows)")
    print(f"Wrote {fab_path} ({len(summary)} lines)")
    print(f"Wrote {md_path}")
    print(f"Fabricated massed total: {fabricated:.1f} kg")
    print(f"TOTAL FABRICATION COST: PHP {totals['total']:,.2f} ({priced}/{len(rows)} rows priced)")


if __name__ == "__main__":
    main()
