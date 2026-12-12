---
description: Read-only validation of all (or one) thresher parts — validity, volume, bbox, interfaces
agent: general
subagent: true
---

Validate thresher geometry. $ARGUMENTS optionally names one module (e.g. `drum`) to
validate only that module; with no argument, validate **all 11 builders / 17 shapes**.

Hard constraints: do not edit, create, or delete any project files. Do not run
`main_assembly.py` or any exporter (they write to `freecad_live/`, `parts/`, `exports/`).
Validation happens in memory only. If you need a throwaway script, put it in the temp
directory outside the repo and delete it afterwards.

Method:

1. With `.\.venv\Scripts\python.exe`, put `thresher_cad/` at the front of `sys.path`
   and import each builder listed in AGENTS.md. Call each `build_*()` **once,
   sequentially** (the perforated drum is slow and memory-heavy — do not parallelise).
2. Normalise results: tuple → each item in order; `cq.Workplane` → `.val()`;
   `cq.Compound`/`cq.Shape` as-is. Pair each shape with its canonical part name from
   AGENTS.md. If a builder returns a different count than AGENTS.md documents, report
   that as a finding.
3. If one builder raises, record its traceback (last ~15 lines), continue with the
   remaining builders, and report all failures at the end — never stop at the first.
4. Per shape record: canonical name, `isValid()`, solids count, volume (mm³),
   bounding-box lengths (X/Y/Z mm) and min/max. Flag invalid shapes, empty compounds,
   and zero/negative volumes as FAIL; everything else PASS.
5. Interface sanity from `config.py` values (read them, don't hard-code expectations):
   print `SHAFT_DIA`, `COVER_BORE_DIA`, `WALL_SHAFT_BORE_DIA`, the seal dimensions used
   in `drum.py`, `CYL_CENTER_Z`, `CYL_DIA`, `PULLEY_OD`, and `HOLE_*`. State plainly
   only arithmetic facts (e.g. "bore 55 > shaft 50: 2.5 mm radial clearance") and flag
   inversions (bore ≤ shaft, seal ID < shaft, seal OD > bore). Do not judge physical
   fit beyond the numbers, and do not propose dimension changes.

Report: a table (part | valid | solids | volume | bbox X×Y×Z | result), the interface
numbers with any flags, total elapsed time, and a one-line verdict per builder.
