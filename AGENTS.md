# Thresher CAD — project instructions

Parametric mungbean thresher built with CadQuery (`cadquery==2.8.0`, `ocp-vscode==4.4.0`
in `requirements.txt`). Units are **millimetres**. This file is the operating manual for
working in this repo; follow it before exploring from scratch.

## Layout and single source of truth

- `thresher_cad/config.py` — **single source of truth for all dimensions**, including the
  derived interface constants at the bottom. Change dimensions here, not by hard-coding
  numbers into builders.
- `thresher_cad/*.py` — one `build_*()` per part (see mapping below). There is no
  `__init__.py`; imports are flat (`import config as cfg`), so run scripts by path
  (`python thresher_cad/frame.py`) or put `thresher_cad/` on `PYTHONPATH`. Do not convert
  to a package without updating every import, exporter, command, and CI together.
  Package conversion is deliberately deferred: the flat layout works at this size, and
  the churn/risk is only justified if the module count or external consumers grow.
- `thresher_cad/cq_helpers.py` — shared helpers (`angle_beam`, `to_shape`/`to_shapes`).
  Do not copy helper implementations into builders; import from here. Main builders return
  `cq.Shape` objects (or tuples thereof); the archived pedal/engine prototype
  builders (below) return dicts keyed by sub-part (`to_shapes()` handles both).
- **Main assembly = electric motor only.** Pedal/engine prime movers are
  **incubated/frozen Phase 2 prototypes** in `prototypes/phase2_variants/`
  (pedal_drive, engine_drive, main_assembly_pedal 20 parts, main_assembly_engine
  22 parts, archived check_variants.py) — see that folder's README. They are
  excluded from CI, `tests/check_geometry.py`, `docs/bom.*` and all exports:
  **do not edit them for main-assembly changes**. Their `PEDAL_*`/`ENGINE_*`
  constants stay in `config.py`, allowlisted by the gate's static check.
  (History: Q8/Q9 standalone variants, later integrated into the registry
  pattern; carriage likewise began standalone.) `thresher_cad/carriage.py` IS
  integrated in the main registry (machine coordinates: ground at Z=-350,
  verified by the active `tests/check_carriage.py` + geometry gate). The
  archived assemblies reuse `main_assembly.build_entries/push_to_freecad`,
  push to their own `freecad_live_pedal|engine/` staging *inside* the archive
  folder, and swap in `build_frame(include_motor_mount=False)` (slim frame,
  X≤1000); the main assembly keeps the default. Engine note retained: engine
  unit must be removed from its plate before towing (wheel fouls low mount).
- `parts/*.step`, `exports/*` (STEP/GLB/SVG), `thresher_cad/freecad_live/*.brep` +
  `manifest.json`, and `live_preview.brep` are **generated outputs — never edit them by
  hand**. Regenerate them from code (see Commands).
- `README.md` is UTF-8 markdown. When a slash command in `.opencode/commands/` is
  added, renamed, or removed, update the "OpenCode Commands" table in `README.md`
  in the same commit so the notes stay current.

## Prototype tiers (development ladder)

One machine, three build levels. The budget build is the field prototype, the
standard build is constructed from its findings, and premium materials are used
only once the standard is proven:

1. **Budget** (~PHP 35k) — stationary test mule: no carriage/cyclone/blower
   (the patent feature is deferred), cam-shaken Ø6 screen, basic VFD. Built
   first and tested in the field.
2. **Findings** — test results tabulated and analysed (shelling efficiency,
   kernel damage, throughput, losses, bridging, wear).
3. **Standard** (~PHP 66k) — full machine, mid-market bought units, revised
   from the findings; the first build carrying the cyclone +
   negative-pressure blower patent feature.
4. **Premium** (~PHP 100k, tag `premium-v1`) — premium materials and finish.

Outputs: premium `docs/bom.*`; standard `docs/standard/*`; budget
`docs/budget/*`. Profiles: `export_bom.py --profile {premium,standard,budget}`,
`main_assembly.py --profile budget`, `export_step.py --profile budget`,
`render_views.py --profile budget --dims`. Pricing is in `pricing/`; all three
BOMs are gated by `tests/check_bom_cost.py`.

## Part builders (canonical names from `assembly.py` PART_SPECS)

| Module | Function | Returns (canonical part names) |
|---|---|---|
| `frame.py` | `build_frame()` | `AngleBarFrame_WithBrackets` |
| `surface_top.py` | `build_surface_top()` | `SurfaceTop_Punched` |
| `drum.py` | `build_drum_assembly()` | `DrumWithSquarePassage`, `EndCovers_6mm_Seal68_2x`, `RotaryShaftSeals_50x68x8_2x` |
| `bearings.py` | `build_bearings()` | `FlangeBearings_UCF210_2x` |
| `shaft_assembly.py` | `build_shaft_assembly()` | `SpikedShaft_50mm_1250Long`, `Pulley_300mmOD_Outside` |
| `funnel.py` | `build_funnel()` | `SquareFunnel_500to700` |
| `exit_funnel.py` | `build_exit_funnel()` | `ExitFunnel_1000x750_to_500x200` |
| `external_walls.py` | `build_external_walls()` | `ExternalWalls_3mm` |
| `aspirator_hood.py` | `build_aspirator_hood()` | `AspiratorHood_Z450_to_600` |
| `winnowing_screen.py` | `build_winnowing_screen()` | `WinnowingScreen_500x200` |
| `cyclone_blower.py` | `build_cyclone_blower()` | `CycloneSeparator_200mm`, `SuctionBlower_200mm` |
| `motor_mount.py` | `build_motor_mount()` | `MotorMountBracket`, `MotorAndDrivePulley_75mm`, `VBelt_Drive` |
| `carriage.py` | `build_carriage()` | `CarriageSubframe`, `TrailerWheels_610_2x`, `JackStands_4x` |
| `guards.py` | `build_guards()` | `BeltGuard_MainDrive`, `ShaftEndGuard_Left`, `FeedThroatGrate_G3` |
| `controls.py` | `build_controls()` | `ControlEnclosureAndDisconnects` |

Assembly wiring lives in **one registry**: `thresher_cad/assembly.py` (`PART_SPECS`)
holds each part's builder, canonical name, CSS/RGBA colours, and legacy
presentation/cutaway GLB aliases. `main_assembly.py` and all exporters consume it via
`build_parts()` / `assembly_entries(profile)`. Adding, removing, or renaming a part
means updating the registry (+ its builder) **only** — do not reintroduce per-consumer
builder/name lists.

## How to run things

Use the project venv on Windows: `.\.venv\Scripts\python.exe`.

- Single part preview (script mode also pushes to the OCP VS Code viewer):
  `.\.venv\Scripts\python.exe thresher_cad\drum.py`
- Full assembly → FreeCAD live staging (`thresher_cad/freecad_live/`):
  `.\.venv\Scripts\python.exe thresher_cad\main_assembly.py`
- Fabrication STEP files (`parts/*.step` + full assembly):
  `.\.venv\Scripts\python.exe thresher_cad\export_step.py`
- Presentation GLB: `export_presentation_3d.py` · Cutaway GLB: `export_cutaway_3d.py`
- 4-view SVG sheet: `render_views.py`
- Archived Phase 2 prototype assemblies (incubated, manual only):
  `prototypes/phase2_variants/main_assembly_pedal.py` / `main_assembly_engine.py`
  (+ archived `check_variants.py` there)
- DXF flat patterns: `export_dxf.py` → `dxf/` · BOM (main electric-motor only):
  `export_bom.py` → `docs/bom.md/.csv`
- Gates: `tests/check_geometry.py` (25 parts), `tests/check_carriage.py` (carriage),
  `tests/check_mungbean.py` (mungbean specs + 450 rpm drive) and
  `tests/check_bom_cost.py` (pricing inputs vs generated BOM)
- Prefer the slash commands below over typing these by hand.

## OpenCode commands (`.opencode/commands/`)

- `/preview <module>` — build one part, report validity/volume/bounding box, show in viewer.
- `/check-geometry [module]` — read-only validation of one or all 25 shapes; no edits, no exports.
- `/check-mungbean` — static check of the design against mungbean specs and the 450 rpm drive.
- `/export-all [step|presentation|cutaway|views]` — regenerate STEP/GLB/SVG outputs sequentially.

## Skill routing (Matt Pocock skills in `.agents/skills/`)

Skills are the decision/diagnosis layer; the slash commands and gate above remain the
execution layer. Route by trigger — do not invoke every skill on every task (small
parameter tweaks go straight to `/preview` + gate):

- **Decision or design intent is unclear** → `grilling`. Work the decision-tree frontier
  in rounds with numbered questions and recommended answers; looking up facts is the
  agent's job (sub-agent if needed), decisions are the owner's. Do not act until shared
  understanding is confirmed.
- **A term is fuzzy, overloaded, or newly resolved** → `domain-modeling`. Update
  `GLOSSARY.md` inline at the moment a term resolves (create it lazily; glossary contains
  no implementation details). Offer an ADR in `docs/adr/` only when all three hold:
  hard to reverse, surprising without context, and a real trade-off was made.
- **"Turn this into a spec"** → `to-spec`, *after* grilling has settled intent (to-spec
  synthesises, it does not interview). Sketch test seams first and confirm them — here
  the preferred seam is the single highest one, `tests/check_geometry.py`. If the issue
  tracker/triage setup (`/setup-matt-pocock-skills`) is not configured, surface that
  instead of inventing a tracker.
- **Architecture friction / refactor hunt** (milestone-scale, follow git-log hot spots —
  not per-task) → `improve-codebase-architecture`. It presents candidates only (visual
  HTML report in temp, strength-rated); on a pick, continue with grilling +
  domain-modeling. If diagnosing-bugs finds no correct test seam, feed that finding here.
- **Any module/interface design or restructuring** → `codebase-design` vocabulary,
  exactly: module, interface, depth, seam, adapter, leverage, locality. Apply the
  deletion test; treat the interface as the test surface; one adapter is a hypothetical
  seam, two make it real. Use its design-it-twice pattern to explore alternative
  interfaces for a deepened module.
- **Invalid solid, gate failure, wrong geometry, or slow build** → `diagnosing-bugs`.
  No hypothesizing before a tight red-capable loop exists — here that is
  `tests/check_geometry.py --keys <part>` (or `/preview` for viewer-only symptoms).
  Then minimise, show 3–5 ranked falsifiable hypotheses before testing, probe one
  variable at a time with tagged `[DEBUG-...]` logs, write the regression test at the
  correct seam before the fix, and clean up instrumentation before declaring done.

## Rules for geometry changes

1. **Plan interface impact first.** Most constants are interconnected (e.g. `CYL_DIA`,
   `CYL_CENTER_Z`, `SHAFT_DIA`, bores, Z-stack heights). Before editing, list every file
   that references the changed constant — grep `cfg.NAME`. Config access is direct
   (`cfg.NAME`) only: `getattr(cfg, "NAME", fallback)` is banned and the gate's static
   check enforces it, along with no undefined `cfg.*` and no unused constants
   (allowlist: `SHAFT_DIA`, which derives `SHAFT_R` inside `config.py`).
2. **Edit `config.py` + the one affected builder.** Preserve each `build_*()` return
   tuple/order and the canonical part names above. Builders return `cq.Shape` objects
   (or tuples thereof); `cq_helpers.to_shapes()` normalises defensively if needed.
3. **Verify numerically, every time:** shape is valid, volume > 0, bounding box sane.
   A script that merely exits 0 is not proof of correct geometry.
4. **Then verify visually** in the OCP VS Code viewer or FreeCAD, and run
   `main_assembly.py` so `freecad_live/manifest.json` stays consistent.
5. **Export only on request** (`/export-all`). After exporting, confirm output files by
   size **and modification time** — never report success from a stale file left by a
   previous run, and stop at the first failed stage with its traceback.
6. **Human owns design intent.** Do not invent dimensions, clearances, or tolerances
   (shaft/bore/seal fits, sheet thicknesses, belt/pulley sizes). Propose specific values
   and their interface effects; wait for approval on fabrication-critical numbers.
7. Serialise edits to `config.py` and `main_assembly.py`; parallel agents may work on
   independent part builders, but shared interfaces are edited one at a time.

## Geometry gate (tests/)

- `tests/check_geometry.py` is the regression gate (local + CI): all 25 parts must be
  valid solids with volume > 0, match `tests/golden_geometry.json` within 0.2% volume /
  0.1 mm bbox, and pass the interface assertions (shaft/bore/seal fits, pulley bbox Ø vs
  `PULLEY_OD`, funnel-on-deck contiguity, shaft-axis centring, guard clearances vs
  pulley/belt/motor/shaft). Guards (style D: ≤12 mm fab mesh/S1, removable solid belt
  panel, G3 6 mm feed grate) + control enclosure added 2026-12-15 — golden delta is
  additive only (21 existing parts +0.000%).
- Run it before requesting exports: `.\.venv\Scripts\python.exe tests\check_geometry.py`
  (add `--keys cyclone,pulley` for a fast subset while iterating).
- Regenerate the golden file **only** for intentional geometry changes, via
  `tests\check_geometry.py --update-golden`, and explain the per-part volume/bbox delta
  in the commit message. Never regenerate to silence an unexplained failure — an invalid
  solid (e.g. the pre-Phase-1 cyclone) must be fixed, not golden-ised; the script refuses
  to write a golden file for invalid geometry.
- `tests/baseline_geometry.json` is the frozen Phase 0 snapshot (historical); the golden
  file above is the living gate. Do not confuse them.
- The gate's static config check runs first and fails fast (no geometry built): banned
  `getattr(cfg, ...)`, undefined `cfg.*` references, and unused config constants.
- `docs/bom.md` / `docs/bom.csv` are generated by `thresher_cad/export_bom.py` from the
  golden geometry + config (masses, stock, fastener sets from modeled hole patterns;
  main electric-motor assembly only — pedal/engine variant kits are archived in
  `prototypes/phase2_variants/` and excluded). Regenerate after every intentional
  golden update; do not hand-edit. The same run writes `docs/fabrication-cost.csv`
  from the hand-maintained inputs in `pricing/` (price book, labor model,
  assumptions; `roi_inputs.csv` is reserved for the future ROI step). A separate
  budget-prototype profile writes `docs/budget/*` from `pricing/price_book_budget.csv`
  (see `docs/budget-prototype.md`); the premium outputs are tagged `premium-v1` and
  are never overwritten by it.
- Other gates: `tests/check_carriage.py` (carriage clearances, tongue load),
  `tests/check_mungbean.py` (bean/pod profile vs drum perforation, feed grate,
  winnowing screen, drum annulus, and the 450 rpm drive) and
  `tests/check_bom_cost.py` (pricing inputs vs generated BOM and cost totals).
  CI runs all four.

## Known pitfalls

- `live_preview.brep` at the repo root is a legacy artifact: `frame.py` no longer writes
  it (its hard-coded absolute-path export was removed in Phase 6). For previews use
  module `__main__` viewer blocks or `main_assembly.py` → `freecad_live/`. Prefer
  import-and-validate over script mode in headless/CI contexts.
- Pulley names match geometry: `PULLEY_OD = 300` (Ø300; owner decision A in Phase 5,
  renamed from stale 150mm names — geometry unchanged). Do not rename or resize the
  pulley without updating `assembly.py` PART_SPECS, `parts/` filenames, and the
  FreeCAD manifest together.
- Generated-file churn: re-running `main_assembly.py` rewrites `freecad_live/*.brep`
  with OCC face-orientation flag flips (geometry identical), and `export_dxf.py`
  rewrites DXF handles/headers — both show as large text diffs. Before committing
  artifacts, stage only the files whose geometry actually changed and restore the
  rest (`git checkout -- <unrelated breps>`); never commit churn blindly.
- `ocp_vscode.show()` only runs under `__main__` (or inside a try/except in
  `main_assembly.py`). Headless code paths must not require the viewer on port 3939.
- The drum's perforations (`HOLE_DIA`, `HOLE_PITCH` in `config.py`) dominate build time
  and STEP size (`DrumWithSquarePassage.step` is ~16 MB). Keep `HOLE_PITCH >= 15` unless
  the user explicitly accepts the slower, heavier model.
- `cq.Workplane("XZ")` has its normal along **-Y**: `offset=+d` puts the sketch at
  Y=-d. This silently disabled both pulley grooves (profile at Y=-W/2 revolved about
  Y=+W/2) until 2026-12-15 - always check the bbox of a revolved cutter against the
  part it is meant to cut.
- CI (`.github/workflows/build_cad.yml`) runs `tests/check_geometry.py` (geometry gate),
  `tests/check_carriage.py`, `tests/check_mungbean.py`, `tests/check_bom_cost.py`, then
  `export_step.py` + presentation exporters on Ubuntu and
  uploads STEP and GLB/SVG artifacts (60 min timeout — perforated drum/screen renders are
  slow). It must use
  `requirements.txt` and `PYTHONPATH=thresher_cad`; there are
  no other build scripts in this repo (old `parts/sub_*.py` / `assemblies/` paths were
  stale and have been removed).

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, use the graph before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. For a precise structural lookup, run a terse `file:line` command — `graphify def NAME`, `graphify callers NAME` / `graphify callees NAME` (add `--depth 3` for callers of callers), `graphify chain FROM TO`, `graphify importers FILE`, `graphify tests NAME`, or `graphify outline FILE`; `callers` already cross-checks with rg, so do not grep again to confirm. Use `graphify query "<question>"` for a broad question about how a feature spans files. Read raw files only for the lines these commands point to. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.