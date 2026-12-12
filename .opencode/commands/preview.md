---
description: Build one thresher part, show it in the viewer, report validity/volume/bbox
agent: build
---

Preview the thresher part named $ARGUMENTS (a module name such as `drum`, `frame`,
`cyclone_blower`, or `motor_mount`; see the builder mapping in AGENTS.md). If no
argument was given, list the available part modules and stop — do not guess.

Do not edit any source files during /preview. This command builds and reports only;
wait for a follow-up instruction before fixing anything.

1. Run the module in script mode so it displays in the OCP VS Code viewer:
   `.\.venv\Scripts\python.exe thresher_cad\<module>.py`
   Capture the output, any traceback, and the elapsed time. Expect the drum to be slow.
2. Regardless of the script-mode result, run an import-and-validate pass with the same
   venv Python: put `thresher_cad/` at the front of `sys.path`, import the module, call
   its `build_*()` function, and normalise the result (tuple → each item; `cq.Workplane`
   → `.val()`). For every returned shape report: index/canonical part name (from
   AGENTS.md), `isValid()`, number of solids, volume in mm³, and bounding box
   (X/Y/Z lengths and min/max coordinates, in mm).
3. If script mode failed only because `ocp_vscode`/the viewer is unavailable but the
   import pass built valid geometry, say so explicitly — geometry OK, viewer unavailable
   are different results. Note `frame.py` script mode also rewrites `live_preview.brep`
   via a hard-coded absolute path; mention it if you ran it.
4. Report in a table: part, script-mode result, valid?, volume, bbox, elapsed time.
   Flag any invalid shape, zero/negative volume, or name that differs between the
   module's `__main__` display names and the canonical names in AGENTS.md
   (including the known `PULLEY_OD = 300` vs `150mm` naming mismatch — report, don't fix).
