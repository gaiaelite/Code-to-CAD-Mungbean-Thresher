"""Generate the fabrication BOM from the golden geometry + config.

Outputs docs/bom.md and docs/bom.csv. Volumes/solids come from
tests/golden_geometry.json (gate-verified, so the BOM cannot drift from the
geometry the gate checks); dimensions/thicknesses come from config.py.
Variant kits (pedal/engine) are built live for their masses.

Masses: mild steel 7850 kg/m3, cast iron 7200, PTFE 2200, rubber 1200.
Bought-unit envelope solids (motor, blower) are not density-multiplied -
their catalogue/placeholder masses are noted instead.
"""

import csv
import json
import math
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import config as cfg  # noqa: E402
from assembly import PART_SPECS  # noqa: E402

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = REPO_ROOT / "tests" / "golden_geometry.json"

STEEL = 7.85e-6      # kg per mm3
CAST_IRON = 7.20e-6
PTFE = 2.20e-6
RUBBER = 1.20e-6


def belt_pitch_length(cy1, cz1, r1, cy2, cz2, r2):
    """Open-belt pitch length between two pulleys (centres in Y/Z)."""
    c = math.hypot(cy2 - cy1, cz2 - cz1)
    alpha = math.asin((r1 - r2) / c)
    return 2 * c * math.cos(alpha) + math.pi * (r1 + r2) + 2 * alpha * (r1 - r2)


def part_rows(golden_by_key):
    """Fabricated/bought rows for the 18 registry parts, in registry order."""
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
                        1, STEEL, "Paint top, bare cutout edges", "34x M6 holes (26 flange + 8 funnel)"),
        "drum": ("Mild steel", f"Shell sheet {cfg.CYL_WALL:.0f} mm rolled Ø{cfg.CYL_DIA:.0f}x{cfg.CYL_LEN:.0f} "
                   "perforated (DXF flat patterns available) + square chute panels + welded end rings Ø540/480x6",
                 1, STEEL, "Bare/oiled inside, paint outside", "CAD Ø0.5 mesh is nominal visual only; fabrication perforation is the DXF pattern (Ø6 pitch10 staggered, chute opening skipped) - confirm with bean sample before batch"),
        "end_covers": ("Mild steel", f"Plate {cfg.COVER_THICK:.0f} mm Ø{cfg.END_RING_OD:.0f} (DXF available)",
                       2, STEEL, "Paint", "Ø55 seal bore, 8x Ø9 on PCD510"),
        "shaft_seals": ("PTFE", f"Rotary seal Ø{cfg.COVER_BORE_DIA:.0f} bore x {cfg.COVER_THICK:.0f} wide (modeled envelope)",
                        2, PTFE, "-", "Verify standard seal size vs modeled envelope at purchase"),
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
        "motor_unit": ("Bought electric motor (envelope modeled)", "Placeholder motor + Ø75 drive pulley (see spec: rating TBD)",
                       1, None, "-", "Mass TBD at motor selection; pulley Ø75 included in envelope volume, not massed"),
        "carriage_subframe": ("Mild steel", "50x50x5 angle subframe + coupler plate/socket",
                              1, STEEL, "Paint", "Bearer rails bolted to frame bottom beams (4x M12 saddle bolts + spacers); 50mm ball coupler at Y=-650"),
        "trailer_wheels": ("Rubber tyre, steel rim/hub", "Ø560 trailer wheel 5.70-8 class (bought)",
                           2, None, "-", "Envelope modeled; select >=350kg/wheel rating at purchase, mass TBD"),
        "jack_stands": ("Mild steel", "50mm tube screw jacks (envelope modeled)",
                        4, STEEL, "Paint", "Parked position modeled (feet at ground Z=-350); raise before towing"),
        "v_belt": ("Rubber/fabric V-belt", None, 1, RUBBER, "-",
                   f"Pitch length ~{belt_pitch_length(cfg.W/2, cfg.CYL_CENTER_Z, cfg.PULLEY_OD/2, cfg.MOTOR_CENTER_Y, cfg.MOTOR_SHAFT_Z, cfg.DRIVE_PULLEY_OD/2):.0f} mm (computed)"),
    }

    rows = []
    for spec_entry in PART_SPECS:
        key = spec_entry.key
        material, stock, qty, density, finish, notes = spec[key]
        vol = golden_by_key[key]["volume_mm3"]
        if density is None:
            unit_mass = None
        elif density > 1:  # fixed kg per unit (bought bearings)
            unit_mass = density
        else:
            unit_mass = vol / qty * density
        rows.append({
            "section": "Fabricated" if density is not None and key != "flange_bearings" else "Bought",
            "item": spec_entry.name,
            "qty": qty,
            "material": material,
            "stock_or_spec": stock if stock else "V-belt (see notes)",
            "unit_mass_kg": unit_mass,
            "total_mass_kg": (unit_mass * qty) if unit_mass is not None else None,
            "finish": finish,
            "notes": notes,
        })
    return rows


def fastener_rows():
    def row(item, qty, spec, notes):
        return {"section": "Fasteners", "item": item, "qty": qty, "material": "Steel, zinc-plated",
                "stock_or_spec": spec, "unit_mass_kg": None, "total_mass_kg": None,
                "finish": "-", "notes": notes}

    flange_holes = 26  # per 1000x750 joint (cq_helpers.rect_flange_bolt_positions)
    return [
        row("M6 hex bolt + nut + washer sets", flange_holes * 2 + 8 + 8 + 4,
            "ISO coarse M6", "Walls-exit 26 + walls-deck 26 + funnel-deck 8 + hood-exit 8 + screen 4"),
        row("M8 hex bolt + nut + washer sets", 8 * 2 + 6 + 4,
            "ISO coarse M8 (Ø9 clearance holes modeled)", "End covers 8x2 + vortex flange 6 + blower-to-rails 4"),
        row("M12 hex bolt + nut + washer sets (+spacer sleeves)", 4,
            "ISO coarse M12 (Ø13 clearance holes modeled)", "Carriage saddle joints rail-to-frame through angle legs"),
        row("M14 hex bolt + nut + washer sets", 4 * 2,
            "ISO coarse M14 (Ø16 holes in UCF210 flanges)", "Flange-bearing mounting through wall + reinforcement plate"),
    ]


def variant_rows():
    from engine_drive import build_engine_drive
    from pedal_drive import build_pedal_drive

    rows = []
    pedal = build_pedal_drive()
    rows.append({"section": "Variant: pedal", "item": "Pedal crankset (chainring Ø180, 170 mm arms, pedals)",
                 "qty": 1, "material": "Bicycle components (alloy/steel)",
                 "stock_or_spec": "44T chainring, BB axle, bought pedals",
                 "unit_mass_kg": None, "total_mass_kg": None, "finish": "-",
                 "notes": f"Envelope volume {pedal['pedal_crankset'].Volume():.0f} mm3 (steel density not applicable)"})
    def _pitch_r(teeth):
        return 12.7 / (2 * math.sin(math.pi / teeth))

    rows.append({"section": "Variant: pedal", "item": "Bicycle trainer module (frame + stands)",
                 "qty": 1, "material": "Mild steel", "stock_or_spec": "Ø32 frame tubes, 6 mm plate stands (envelope modeled)",
                 "unit_mass_kg": pedal["bicycle_trainer"].Volume() * STEEL,
                 "total_mass_kg": pedal["bicycle_trainer"].Volume() * STEEL, "finish": "Paint",
                 "notes": "Detachable stationary-bike module; floor-bolted feet, BB pedestal, dropout plates"})
    rows.append({"section": "Variant: pedal", "item": "Rear hub assembly (hub + cluster + output sprocket)",
                 "qty": 1, "material": "Steel (bought hub/cluster)", "stock_or_spec": f"Cluster {cfg.PEDAL_CLUSTER_TEETH}T + output {cfg.PEDAL_OUTPUT_TEETH}T sprockets",
                 "unit_mass_kg": None, "total_mass_kg": None, "finish": "-",
                 "notes": "Coaxial on hub axle at Y620/Z450 (bike reversed, seat front side); overall ratio 5.5x (~385 rpm at 70 rpm cadence)"})
    rows.append({"section": "Variant: pedal", "item": "Bicycle chain + drive chain",
                 "qty": "1 + 1", "material": "Steel chain",
                 "stock_or_spec": f"Stage 1 ~{belt_pitch_length(cfg.PEDAL_BB_Y, cfg.PEDAL_BB_Z, _pitch_r(cfg.PEDAL_CHAIN_RING_TEETH), cfg.PEDAL_HUB_Y, cfg.PEDAL_HUB_Z, _pitch_r(cfg.PEDAL_CLUSTER_TEETH)):.0f} mm, stage 2 ~{belt_pitch_length(cfg.PEDAL_HUB_Y, cfg.PEDAL_HUB_Z, _pitch_r(cfg.PEDAL_OUTPUT_TEETH), cfg.W/2, cfg.CYL_CENTER_Z, _pitch_r(12)):.0f} mm",
                 "unit_mass_kg": None, "total_mass_kg": None, "finish": "-",
                 "notes": "Standard bicycle chain lengths (pitch 12.7)"})
    rows.append({"section": "Variant: pedal", "item": "Drum cog + adapter hub",
                 "qty": 1, "material": "Steel",
                 "stock_or_spec": f"Cog Ø{cfg.PEDAL_COG_OD:.0f} (~12T) on Ø70 adapter hub",
                 "unit_mass_kg": pedal["drum_sprocket"].Volume() * STEEL,
                 "total_mass_kg": pedal["drum_sprocket"].Volume() * STEEL, "finish": "Paint",
                 "notes": "Replaces driven pulley in pedal mode (same shaft stub/plane)"})

    engine = build_engine_drive()
    rows.append({"section": "Variant: engine", "item": "Engine mount (rails + slotted plate + feet)",
                 "qty": 1, "material": "Mild steel", "stock_or_spec": "Angle rails + 8 mm slotted plate",
                 "unit_mass_kg": engine["engine_mount"].Volume() * STEEL,
                 "total_mass_kg": engine["engine_mount"].Volume() * STEEL, "finish": "Paint",
                 "notes": "Rails weld to frame right bottom beam; slots along Y for belt tensioning"})
    rows.append({"section": "Variant: engine", "item": "Engine (GX-class, envelope modeled)",
                 "qty": 1, "material": "Bought engine", "stock_or_spec": "Placeholder envelope 190x300x410 mm + tank",
                 "unit_mass_kg": None, "total_mass_kg": None, "finish": "-",
                 "notes": "Select actual engine at purchase; shaft centre Y460/Z430, Ø20 stub"})
    rows.append({"section": "Variant: engine", "item": "V-belt (engine)",
                 "qty": 1, "material": "Rubber/fabric", "stock_or_spec": "Same section as motor belt",
                 "unit_mass_kg": engine["drive_belt"].Volume() * RUBBER,
                 "total_mass_kg": engine["drive_belt"].Volume() * RUBBER, "finish": "-",
                 "notes": f"Pitch length ~{belt_pitch_length(cfg.W/2, cfg.CYL_CENTER_Z, cfg.PULLEY_OD/2, cfg.ENGINE_SHAFT_Y, cfg.ENGINE_SHAFT_Z, cfg.DRIVE_PULLEY_OD/2):.0f} mm (computed)"})
    return rows


def main():
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    golden_by_key = {p["key"]: p for p in golden["parts"]}
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        commit = "unknown"

    rows = part_rows(golden_by_key) + fastener_rows() + variant_rows()

    docs_dir = REPO_ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    csv_path = docs_dir / "bom.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["section", "item", "qty", "material", "stock_or_spec",
                           "unit_mass_kg", "total_mass_kg", "finish", "notes"]
        )
        writer.writeheader()
        for r in rows:
            writer.writerow({k: ("" if r[k] is None else (round(r[k], 3) if isinstance(r[k], float) else r[k]))
                             for k in writer.fieldnames})

    md_path = docs_dir / "bom.md"
    lines = [
        "# Bill of Materials — Mungbean Thresher (Phase 7)",
        "",
        f"Generated by `thresher_cad/export_bom.py` from `tests/golden_geometry.json` "
        f"(source commit `{commit}` at generation) + `config.py`. Regenerate after any "
        "intentional geometry change (golden update) — do not hand-edit.",
        "",
        "Masses: mild steel 7850 kg/m³, cast iron 7200, PTFE 2200, rubber 1200, "
        "from modeled material volumes. Bought-unit envelopes (motor, blower, engine) "
        "are **not** density-multiplied — see notes. All dimensions mm unless noted.",
        "",
    ]
    sections = []
    for r in rows:
        if r["section"] not in sections:
            sections.append(r["section"])
    for section in sections:
        lines.append(f"## {section}")
        lines.append("")
        lines.append("| Item | Qty | Material | Stock / spec | Unit mass (kg) | Total (kg) | Finish | Notes |")
        lines.append("|---|---:|---|---|---:|---:|---|---|")
        for r in rows:
            if r["section"] != section:
                continue
            unit = "-" if r["unit_mass_kg"] is None else f"{r['unit_mass_kg']:.2f}"
            total = "-" if r["total_mass_kg"] is None else f"{r['total_mass_kg']:.2f}"
            stock = (r["stock_or_spec"] or "").replace("|", "/")
            notes = (r["notes"] or "").replace("|", "/")
            lines.append(f"| {r['item']} | {r['qty']} | {r['material']} | {stock} | {unit} | {total} | {r['finish']} | {notes} |")
        lines.append("")

    fabricated = sum(r["total_mass_kg"] for r in rows
                     if r["section"] == "Fabricated" and r["total_mass_kg"] is not None)
    lines.append("## Notes")
    lines.append("")
    lines.append(f"- Fabricated + bought massed items total ≈ **{fabricated:.1f} kg** "
                 "(excludes motor/blower/engine bought-unit masses, marked TBD).")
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
    print(f"Wrote {md_path}")
    print(f"Fabricated+bought massed total: {fabricated:.1f} kg")


if __name__ == "__main__":
    main()
