# Graph Report - Code-to-CAD-Mungbean-Thresher  (2026-12-15)

## Corpus Check
- 41 files · ~42,114 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 3, .csv 1)

## Summary
- 250 nodes · 570 edges · 17 communities (16 shown, 1 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.71)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6faf7574`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- guards.py
- check_geometry.py
- assembly_entries
- export_dxf.py
- carriage.py
- with
- build_parts
- controls.py
- interface
- interface
- interface
- interface
- hitl-loop.template.sh
- interface
- interface
- assembly.py
- main

## God Nodes (most connected - your core abstractions)
1. `_new_doc()` - 15 edges
2. `export_all_dxf()` - 14 edges
3. `main()` - 13 edges
4. `rect_bolt_positions()` - 13 edges
5. `build_parts()` - 13 edges
6. `assembly_entries()` - 12 edges
7. `rect_flange_bolt_positions()` - 11 edges
8. `angle_beam()` - 10 edges
9. `with` - 8 edges
10. `_rect()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_geometry.py → thresher_cad/assembly.py
- `main()` --calls--> `assembly_entries()`  [INFERRED]
  tests/generate_baseline.py → thresher_cad/assembly.py
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/assembly.py
- `main()` --calls--> `build_carriage()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/carriage.py
- `export_deck_dxf()` --calls--> `rect_bolt_positions()`  [EXTRACTED]
  thresher_cad/export_dxf.py → thresher_cad/cq_helpers.py

## Import Cycles
- None detected.

## Communities (17 total, 1 thin omitted)

### Community 0 - "guards.py"
Cohesion: 0.35
Nodes (7): _box(), _build_belt_guard(), _build_feed_throat_grate(), build_guards(), _build_shaft_end_guard(), _mesh_panel_xy(), _mesh_panel_xz()

### Community 1 - "check_geometry.py"
Cohesion: 0.09
Nodes (16): approx(), git_head(), interface_checks(), main(), r3(), shape_record(), static_config_checks(), git_head() (+8 more)

### Community 2 - "assembly_entries"
Cohesion: 0.14
Nodes (15): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+7 more)

### Community 3 - "export_dxf.py"
Cohesion: 0.19
Nodes (21): exit_chute_offsets(), screen_mesh_holes(), _circle(), export_all_dxf(), export_baffle_dxf(), export_chute_panels_dxf(), export_cover_dxf(), export_deck_dxf() (+13 more)

### Community 4 - "carriage.py"
Cohesion: 0.27
Nodes (4): main(), _annulus_x(), build_carriage(), _cylinder_x()

### Community 5 - "with"
Cohesion: 0.11
Nodes (18): runs-on, steps, timeout-minutes, PYTHONPATH, jobs, build-step-files, env, name (+10 more)

### Community 6 - "build_parts"
Cohesion: 0.20
Nodes (7): build_parts(), _expected_counts(), assemble_machine(), build_entries(), push_to_freecad(), _to_rgb_float(), generate_presentation_sheet()

### Community 7 - "controls.py"
Cohesion: 0.53
Nodes (4): _box(), build_controls(), _cyl_y(), _cyl_z()

### Community 8 - "interface"
Cohesion: 0.33
Nodes (5): interface, display_name, short_description, policy, allow_implicit_invocation

### Community 9 - "interface"
Cohesion: 0.33
Nodes (5): interface, display_name, short_description, policy, allow_implicit_invocation

### Community 10 - "interface"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 11 - "interface"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 12 - "hitl-loop.template.sh"
Cohesion: 0.83
Nodes (3): capture(), hitl-loop.template.sh script, step()

### Community 13 - "interface"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 14 - "interface"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 15 - "assembly.py"
Cohesion: 0.09
Nodes (20): build_aspirator_hood(), PartSpec, _annulus_x(), build_bearings(), _cylinder_x(), angle_beam(), rect_bolt_positions(), rect_flange_bolt_positions() (+12 more)

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `with` to `assembly_entries`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `export_all_dxf()` (e.g. with `export_baffle_dxf()` and `export_exit_bottom_flange_dxf()`) actually correct?**
  _`export_all_dxf()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `check_geometry.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08826945412311266 - nodes in this community are weakly interconnected._
- **Should `assembly_entries` be split into smaller, more focused modules?**
  _Cohesion score 0.13852813852813853 - nodes in this community are weakly interconnected._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `assembly.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08644067796610169 - nodes in this community are weakly interconnected._