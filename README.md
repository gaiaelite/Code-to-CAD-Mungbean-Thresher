# Code-to-CAD: Mung Bean Thresher

Parametric 3D CAD model of a mechanical mung bean thresher and pneumatic husk separation system built in Python using **CadQuery** and **OCP CAD Viewer**.

## System Overview (Material & Airflow Path)
This machine separates mung beans from dry pods and dust in five stages:
1. **Hopper Feeding (`funnel.py`, `surface_top.py`):** Unshelled pods load into a `700 x 700 mm` top hopper tapering to a `500 x 500 mm` inlet on the upper deck.
2. **Mechanical Threshing (`drum.py`, `shaft_assembly.py`, `bearings.py`):** A `50 mm` rotating shaft with 6 radial rows of `150 mm` spikes shatters dry pods inside a `500 mm` diameter perforated drum (fabrication perforation Ø6 on the DXF flat pattern; CAD mesh is nominal), sealed at both ends with steel-cased NBR `50 x 68 x 8` rotary shaft seals in welded-boss end covers and supported by UCF210 flange bearings bolted to reinforced end walls.
3. **Gravity Discharge & Dust Isolation (`exit_funnel.py`, `external_walls.py`):** Enclosed upper side walls contain airborne dust while shelled beans drop through a tapered bottom chute (`1000 x 750 mm` to `500 x 200 mm`). Angled internal baffles separate shaft-seal dust from the center bean stream.
4. **Pneumatic Husk Separation (`winnowing_screen.py`, `aspirator_hood.py`, `cyclone_blower.py`):** Below the exit chute (`Z = 450` to `600 mm`), beans land on a static inclined winnowing screen (framed Ø6-perforated panel) inside the aspirator hood; a cross-flow pulls intake air across the falling beans into a `200 mm` duct. A rear-mounted cyclone drops husks downward while the top `200 mm` centrifugal blower exhausts clean air (cyclone + negative-pressure blower = the patent feature, deferred from the budget build).
5. **Structural Frame & Drive (`frame.py`, `motor_mount.py`, `carriage.py`):** A 50x50x5 angle-bar steel frame with dedicated floor-standing support legs carries the main drum, rear cyclone/blower assembly, and a right-side slotted electric-motor mount driving the drum pulley via V-belt (the main assembly prime mover). A detachable two-wheel transport carriage (integrated as assembly parts) bolts under the frame for towing. Safety guards enclose rotating parts (`guards.py`): a mixed mesh/solid belt guard (≤12 mm fab mesh, removable solid service panel), a left shaft-end cup, and a 6 mm-gap feed-throat bar grate; electrical controls are modeled as an envelope (`controls.py`, front-left enclosure + motor disconnect). Assembly total: 25 parts. Pedal/bicycle and engine prime-mover prototypes are **incubated for Phase 2 prototype testing** in `prototypes/phase2_variants/` — see that README; they are not part of the main build, CI, BOM, or exports.

## Prototype Tiers (development ladder)

The same machine is developed in three build levels so field findings drive the next build:

1. **Budget build (~PHP 35k)** — the field-tested prototype: stationary (no carriage), threshing plus a mechanically shaken Ø6 screen, no cyclone/blower (the patent feature is deferred), basic VFD. See `docs/budget-prototype.md`.
2. **Findings** — test results (shelling efficiency, kernel damage, throughput, losses, bridging, wear) are tabulated and analysed.
3. **Standard build (~PHP 66k)** — the full machine with mid-market components, revised from the findings; the first build carrying the cyclone + negative-pressure blower patent feature. See `docs/standard-prototype.md`.
4. **Premium build (~PHP 100k)** — premium materials and bought units once the standard proves the design; preserved as tag `premium-v1` (`docs/bom.md`).

> **Important - adoption is not a CAD problem.** Whether toll operators will pay
> ₱68,000-95,000 upfront, or need 10-12 % crop-share lease-to-own / Landbank / ACEF
> financing, can only be answered by talking to operators, cooperatives and lenders.
> It depends on trust and relationship building that cannot be coded - the numbers in
> this repository only prepare that human-to-human conversation.

## Machine Build Registration
Record each deployed machine with its owner / operator configuration so that
willingness-to-pay (WTP) data can be linked to specific build profiles
(budget / standard / premium).  The registry is a JSONL file
(`docs/registrations.jsonl`) — one line per build, easy to append, stream, or
back up.

**CLI registration** (project venv):

```powershell
# Standard-profile example
.venv\Scripts\python.exe -m thresher_cad.registration ^
    --profile standard ^
    --serial THR-2026-001 ^
    --operator "Juan dela Cruz" ^
    --purchase-date "2026-06-15" ^
    --requested-by "Ramon Mercado" ^
    --farm-location "Brgy. Sto. Nino, Nueva Ecija" ^
    --ha-planted 2.5 ^
    --pods-requested 500 ^
    --output-weight-kg 425 ^
    --payment-type cash
```

**Python API**:

```python
from thresher_cad.registration import register_build, list_registrations

register_build(
    build_profile="standard",
    serial_number="THR-2026-001",
    purchase_date="2026-06-15",
    operator_name="Juan dela Cruz",
    requested_by="Ramon Mercado",
    farm_location="Brgy. Sto. Nino, Nueva Ecija",
    ha_planted=2.5,
    pods_requested=500,
    output_weight_kg=425,
    payment_type="cash",
)

for r in list_registrations(build_profile="standard"):
    print(r)
```

**Collected data per record**

| Field | Description |
|---|---|
| `build_profile` | ``budget`` / ``standard`` / ``premium`` |
| `serial_number` | Machine serial number |
| `purchase_date` | ISO date ``YYYY-MM-DD`` |
| `operator_name` | Name of the operator who uses the machine |
| `requested_by` | Who asked for the operator to use the machine |
| `farm_location` | Free‑text farm / location (e.g. ``Brgy. XXX, Province YY``) |
| `ha_planted` | Hectares of mung bean planted |
| `pods_requested` | Estimated mungbean pods to thresh in the batch |
| `output_weight_kg` | Expected cleaned mungbean output weight (kg) |
| `payment_type` | ``cash`` or ``percentage`` |
| `payment_amount_php` | Cash payment amount in PHP (computed or provided); ``null`` if percentage |
| `payment_percentage` | Percentage of output beans the farmer pays (``null`` if cash) |
| `paid_output_kg` | Weight of cleaned beans the farmer pays with (computed: ``output_weight_kg × percentage / 100``) |
| `paid_pods` | Number of pods the farmer pays with (computed: ``floor(pods_requested × percentage / 100)``) |

**Payment computation**: When ``payment_type="percentage"``, the system computes ``paid_output_kg = output_weight_kg × percentage / 100`` (e.g. 50 kg × 5% = 2.5 kg). The cash equivalent is ``paid_output_kg × price_per_kg_php`` (e.g. 2.5 kg × ₱60 = ₱150). Both ``DEFAULT_PAYMENT_PERCENTAGE`` (5%) and ``PRICE_PER_KG_PHP`` (₱60) are developer-configurable constants in ``thresher_cad/registration.py``. When ``payment_type="cash"``, ``payment_amount_php`` is the amount the farmer pays (computed from weight × default percentage × price, or provided explicitly), and ``payment_percentage``, ``paid_output_kg``, and ``paid_pods`` are ``null``.

**Generated file**: `docs/registrations.jsonl` (JSON lines, one record per build).

## Project Structure
```text
Code-to-CAD-Mungbean-Thresher/
├── thresher_cad/
│   ├── config.py            # Shared parametric dimensions and interface constants
│   ├── frame.py             # Main frame, chute supports, and blower/motor legs
│   ├── surface_top.py       # Upper deck plate with 500x500 mm feed cutout
│   ├── funnel.py            # Top feed hopper (500x500 to 700x700 mm)
│   ├── drum.py              # Perforated threshing cylinder, end covers, and shaft seals
│   ├── bearings.py          # UCF210 flange bearings on reinforced end walls
│   ├── shaft_assembly.py    # 1250 mm spiked rotor shaft and 300 mm driven pulley
│   ├── external_walls.py    # Upper enclosure walls (Z = 1000 to 1500 mm)
│   ├── exit_funnel.py       # Tapered discharge chute with angled dust baffles
│   ├── aspirator_hood.py    # Cross-flow suction hood with front intake louvers
│   ├── winnowing_screen.py  # Static inclined perforated winnowing panel in hood
│   ├── cyclone_blower.py    # 200 mm cyclone separator and top-mounted suction fan
│   ├── motor_mount.py       # Slotted motor platform, drive pulley, and V-belt
│   ├── carriage.py          # Detachable two-wheel transport carriage (integrated)
│   ├── assembly.py          # Single registry: builders, names, colours (25 parts)
│   ├── cq_helpers.py        # Shared angle-bar / shape / bolt-pattern helpers
│   ├── export_step.py       # STEP exports (parts/ + full assembly)
│   ├── export_dxf.py        # Laser-cut DXF flat patterns (dxf/)
│   ├── export_bom.py        # BOM + fabrication cost (docs/bom.*, fabrication-cost.csv)
│   ├── guards.py            # Safety guards: belt guard, shaft cup, feed grate
│   ├── controls.py          # Control enclosure + disconnects (envelope)
│   └── main_assembly.py     # Master assembly (electric motor, 25 components)
├── prototypes/
│   └── phase2_variants/     # INCUBATED Phase 2 prototypes: pedal + engine drives
│                            #   (frozen; excluded from CI/BOM/exports — see its README)
├── parts/                   # Individual exported component CAD files (STEP)
├── exports/                 # Full assembly exports (STEP / GLB / SVG)
├── dxf/                     # Laser-cut flat patterns (covers, deck, panels, drum shell)
├── pricing/                 # Cost inputs: price book, labor model, assumptions, ROI inputs
├── docs/                    # BOM + fabrication cost, Phase 7 spec (specs/), archive/
└── README.md
```

## Quick Start
1. **Activate the virtual environment** in VS Code:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. **Select the Python interpreter** (`Ctrl+Shift+P` -> `Python: Select Interpreter` -> `.\.venv\Scripts\python.exe`).
3. **Open the OCP CAD Viewer** (`Ctrl+K` then `V`) to start the backend on port `3939`.
4. **Render a single part** (fast preview) or the **full machine**:
   ```powershell
   python thresher_cad/frame.py
   python thresher_cad/main_assembly.py
   ```
5. **Verify** (geometry + carriage gates) and **export** fabrication files
   (all for the main electric-motor assembly):
   ```powershell
   python tests/check_geometry.py
   python tests/check_carriage.py
   python tests/check_mungbean.py
   python tests/check_bom_cost.py
   python thresher_cad/export_step.py   # STEP files
   python thresher_cad/export_dxf.py    # laser-cut DXF flat patterns
   python thresher_cad/export_bom.py    # docs/bom.md/.csv + fabrication-cost.csv (main assembly only)
   python thresher_cad/export_bom.py --profile standard   # docs/standard/* (PHP 70k tier)
   python thresher_cad/export_bom.py --profile budget     # docs/budget/*  (PHP 40k tier)
   ```
   Archived Phase 2 prototype operating assemblies (pedal 20 parts / engine
   22 parts; own staging folders, OCP viewer push):
   `python prototypes/phase2_variants/main_assembly_pedal.py` /
   `python prototypes/phase2_variants/main_assembly_engine.py`.

## Fabrication Package

- **BOM & cost (three tiers):** `docs/bom.md` / `docs/bom.csv` + `docs/fabrication-cost.csv` (premium, tag `premium-v1`), `docs/standard/*` (PHP 70k) and `docs/budget/*` (PHP 40k) — all generated by `export_bom.py` from the gate-verified golden geometry and the hand-maintained inputs in `pricing/`; do not hand-edit
- **Laser-cut DXFs:** `dxf/` (covers, deck, wall/exit panels, flange rings, drum shell/end-rings/chute panels, screen mesh)
- **STEP files:** `parts/` (per-part) + `exports/MungbeanThresher_FullAssembly.step`; presentation GLB/SVG in `exports/`
- **Design spec & decisions:** `docs/specs/phase7-fabrication-pilot.md` (fabrication detailing, amendments 1–22); superseded layout proposal archived at `docs/archive/v0.1.txt`
- **Glossary:** `GLOSSARY.md` — canonical machine, variant, and fabrication terms, each with a plain-language public wording
- **Phase 2 prototypes (incubated):** `prototypes/phase2_variants/` — pedal/engine prime movers, frozen for prototype testing; excluded from CI, gates, BOM and exports (restore instructions in its README)
- **CI** (`.github/workflows/build_cad.yml`) re-runs the geometry, carriage, mungbean and BOM-cost gates and rebuilds/uploads STEP and GLB/SVG artifacts on every push/PR (main electric-motor assembly)

## OpenCode Commands

Project-specific slash commands for the CadQuery pipeline, defined in
`.opencode/commands/`. Run them from an OpenCode session in the repo root.
Full operating instructions live in `AGENTS.md`.

| Command | Usage | What it does |
|---|---|---|
| `/preview` | `/preview <module>` | Build one part (e.g. `drum`, `frame`, `cyclone_blower`) in script mode for the OCP VS Code viewer, then validate it in memory. Reports validity, solids, volume (mm3), bounding box, and elapsed time. Does not edit source files. |
| `/check-geometry` | `/check-geometry [module]` | Read-only validation. With no argument, builds all 15 builders / 25 shapes and reports validity, volume, bounding box, plus interface numbers from `config.py`. Runs as a background subagent; edits and exports nothing. |
| `/check-mungbean` | `/check-mungbean` | Read-only mungbean design-compatibility gate: drum perforation vs kernel/pod sizes, feed-grate gap, winnowing screen, drum annulus, and the 75/300 mm belt drive vs the PHILMECH TB17 450 rpm drum speed (VFD setpoint). |
| `/export-all` | `/export-all [step\|presentation\|cutaway\|views]` | Regenerates exports sequentially and verifies each output by fresh modification time and non-zero size. With no argument, runs all four stages: `step` (25 `parts/*.step` + full assembly STEP), `presentation` (GLB), `cutaway` (cutaway GLB), `views` (4-view SVG sheet). Overwrites generated files in `parts/` and `exports/`. |

Examples:

```text
/preview drum
/check-geometry
/export-all step
```

Direct shell equivalents (Windows, project venv):

```powershell
.\.venv\Scripts\python.exe thresher_cad\<module>.py        # single-part preview
.\.venv\Scripts\python.exe thresher_cad\main_assembly.py    # full assembly to freecad_live/
.\.venv\Scripts\python.exe thresher_cad\export_step.py      # STEP files
.\.venv\Scripts\python.exe thresher_cad\render_views.py     # 4-view SVG sheet
```

> Maintenance: when a command in `.opencode/commands/` is added, renamed, or
> removed, update the table above in the same commit so these notes stay current.

