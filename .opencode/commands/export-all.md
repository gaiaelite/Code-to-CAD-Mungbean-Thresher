---
description: Regenerate STEP/GLB/SVG outputs sequentially and verify each file (size + mtime)
agent: build
---

Regenerate thresher export files. $ARGUMENTS optionally selects one stage —
`step`, `presentation`, `cutaway`, or `views`; with no argument run all four.

Rules: do not edit any source files. Exports overwrite generated files in `parts/` and
`exports/` — that is expected; do not delete outputs beforehand, and do not commit.
Run stages **sequentially, never in parallel** (each rebuilds the full assembly).
Use `.\.venv\Scripts\python.exe` and run scripts from the repo root, e.g.
`.\.venv\Scripts\python.exe thresher_cad\export_step.py`.

Stages and expected outputs:

1. `step` → `thresher_cad/export_step.py` → 21 files `parts/<PartName>.step` plus
   `exports/MungbeanThresher_FullAssembly.step`
2. `presentation` → `thresher_cad/export_presentation_3d.py` →
   `exports/MungbeanThresher_3D_Presentation.glb`
3. `cutaway` → `thresher_cad/export_cutaway_3d.py` →
   `exports/MungbeanThresher_Cutaway_3D.glb`
4. `views` → `thresher_cad/render_views.py` →
   `exports/MungbeanThresher_4View_Presentation.svg` and
   `exports/views/{front,top,side,iso}.svg`

For each stage: note the start time, run it, then verify every expected output exists
with a fresh modification time (after the start time) and non-zero size. If a stage
fails, stop immediately, show the traceback tail, and report which later stages were
not run — never claim success based on files from a previous run. If a stage succeeds
but an expected file is missing or stale, report that stage as FAILED.

Final report: table of stage → outputs → size (MB) → modified time, elapsed time per
stage and total, and an explicit PASS/FAIL per requested stage.
