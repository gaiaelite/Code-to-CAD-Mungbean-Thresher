# Phase 2 prototypes — INCUBATED / FROZEN

**Status: quarantined for Phase 2 prototype testing.** The pedal (bicycle-trainer)
and gasoline-engine prime-mover prototypes were isolated here so they cannot be
affected by — or block — changes to the main build. The **main assembly is the
electric-motor configuration only** (`thresher_cad/main_assembly.py`, 21 parts).

## Rules while incubated

- Do **not** edit these files for main-assembly work (guards, electricals,
  geometry, BOM, exports). Main changes go in `thresher_cad/` + `config.py`.
- These files are **excluded** from: CI (`.github/workflows/build_cad.yml`),
  `tests/check_geometry.py`, `docs/bom.md/.csv`, and all exports in
  `exports/` / `parts/` / `dxf/`.
- `PEDAL_*` / `ENGINE_*` constants deliberately **remain in
  `thresher_cad/config.py`** (single source of truth, allowlisted by the
  geometry gate's static unused-constant check) so this code still runs as-is.
- Carriage code/checks are **not** here — the carriage is integrated in the
  main electric-motor assembly (`thresher_cad/carriage.py`, verified by the
  active `tests/check_carriage.py`).

## Contents

| File | What |
|---|---|
| `pedal_drive.py` | Two-stage bicycle-trainer pedal drive (44T → 16T → 24T → 12T drum cog, 5.5×, reversed bike / front seat) |
| `engine_drive.py` | GX-class engine adapter on slotted ground rails, V-belt to Ø300 drum pulley |
| `main_assembly_pedal.py` | Operating assembly, pedal drive (20 parts, slim frame, no carriage) |
| `main_assembly_engine.py` | Operating assembly, engine drive (22 parts incl. carriage; engine unit must be removed before towing — wheel fouls low mount) |
| `check_variants.py` | Archived verification (validity, drive-plane/coaxial, chain/belt engagement, carriage clearances) |
| `freecad_live_pedal/`, `freecad_live_engine/` | Generated FreeCAD staging (git-ignored outputs, not source) |

## Run standalone (prototype testing only)

From the repo root, with the project venv:

```powershell
.\.venv\Scripts\python.exe prototypes\phase2_variants\check_variants.py
.\.venv\Scripts\python.exe prototypes\phase2_variants\main_assembly_pedal.py   # pushes freecad_live_pedal/ here + OCP viewer
.\.venv\Scripts\python.exe prototypes\phase2_variants\main_assembly_engine.py  # pushes freecad_live_engine/ here + OCP viewer
```

Each script inserts `thresher_cad/` on `sys.path` itself, so no `PYTHONPATH`
setup is needed; main-machine builders are imported from there unchanged.

## How to restore (un-incubate)

1. `git mv prototypes/phase2_variants/<file> thresher_cad/` (builders + assemblies),
   `git mv prototypes/phase2_variants/check_variants.py tests/`.
2. Remove the `sys.path` inserts / frozen headers if desired.
3. Restore the CI step (`python tests/check_variants.py`), re-add
   `variant_rows()` to `thresher_cad/export_bom.py` (`git revert` of the
   isolation commit is the fastest way), and remove `PEDAL_*`/`ENGINE_*` from
   the gate allowlist in `tests/check_geometry.py` if they become main again.
4. Re-run `tests/check_geometry.py` + `tests/check_variants.py` and regenerate
   the BOM/exports.
