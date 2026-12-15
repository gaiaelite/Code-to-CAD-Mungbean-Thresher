---
description: Check the CAD against mungbean physical specs and the TB17 450 rpm drum speed
agent: build
---

Run the mungbean design-compatibility gate and report its result.

Read-only validation: do not edit, create, or delete any project files during this command.

1. Run from the repo root with the project venv:
   `.\.venv\Scripts\python.exe tests\check_mungbean.py`
2. Report every `[PASS]`, `[FAIL]`, `[WARN]` and `[INFO]` line verbatim, then the final verdict.
3. If a check fails, name it and the interface values it compares (drum perforation, feed
   grate, winnowing screen, drum annulus, drive ratio, tip speed). Do not change any
   dimension unless the user asks for it.
