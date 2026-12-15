# Graph Report - Code-to-CAD-Mungbean-Thresher  (2026-12-15)

## Corpus Check
- 42 files · ~46,220 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: .csv 6, (none) 3)

## Summary
- 270 nodes · 609 edges · 22 communities (21 shown, 1 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.73)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b1939abb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- guards.py
- check_geometry.py
- assembly_entries
- export_dxf.py
- export_bom.py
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
- cq_helpers.py
- build_bearings
- config.py
- carriage.py
- rect_bolt_positions
- angle_beam
- assembly.py

## God Nodes (most connected - your core abstractions)
1. `_new_doc()` - 15 edges
2. `export_all_dxf()` - 14 edges
3. `main()` - 13 edges
4. `rect_bolt_positions()` - 13 edges
5. `build_parts()` - 13 edges
6. `assembly_entries()` - 12 edges
7. `main()` - 11 edges
8. `rect_flange_bolt_positions()` - 11 edges
9. `angle_beam()` - 10 edges
10. `build_bearings()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_geometry.py → thresher_cad/assembly.py
- `main()` --calls--> `assembly_entries()`  [INFERRED]
  tests/generate_baseline.py → thresher_cad/assembly.py
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/assembly.py
- `main()` --calls--> `build_carriage()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/carriage.py
- `build_surface_top()` --calls--> `rect_bolt_positions()`  [EXTRACTED]
  thresher_cad/surface_top.py → thresher_cad/cq_helpers.py

## Import Cycles
- None detected.

## Communities (22 total, 1 thin omitted)

### Community 0 - "guards.py"
Cohesion: 0.35
Nodes (7): _box(), _build_belt_guard(), _build_feed_throat_grate(), build_guards(), _build_shaft_end_guard(), _mesh_panel_xy(), _mesh_panel_xz()

### Community 1 - "check_geometry.py"
Cohesion: 0.08
Nodes (15): main(), read_csv(), approx(), git_head(), interface_checks(), main(), r3(), shape_record() (+7 more)

### Community 2 - "assembly_entries"
Cohesion: 0.14
Nodes (15): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+7 more)

### Community 3 - "export_dxf.py"
Cohesion: 0.23
Nodes (20): exit_chute_offsets(), screen_mesh_holes(), _circle(), export_all_dxf(), export_baffle_dxf(), export_chute_panels_dxf(), export_cover_dxf(), export_deck_dxf() (+12 more)

### Community 4 - "export_bom.py"
Cohesion: 0.16
Nodes (13): _apply_cost(), belt_pitch_length(), cost_summary(), fastener_rows(), row(), hardware_rows(), row(), load_assumptions() (+5 more)

### Community 5 - "with"
Cohesion: 0.11
Nodes (18): runs-on, steps, timeout-minutes, PYTHONPATH, jobs, build-step-files, env, name (+10 more)

### Community 6 - "build_parts"
Cohesion: 0.20
Nodes (7): build_parts(), _expected_counts(), assemble_machine(), build_entries(), push_to_freecad(), _to_rgb_float(), generate_presentation_sheet()

### Community 7 - "controls.py"
Cohesion: 0.57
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

### Community 15 - "cq_helpers.py"
Cohesion: 0.22
Nodes (5): rect_flange_bolt_positions(), to_shape(), to_shapes(), build_external_walls(), build_surface_top()

### Community 16 - "build_bearings"
Cohesion: 0.38
Nodes (3): _annulus_x(), build_bearings(), _cylinder_x()

### Community 17 - "config.py"
Cohesion: 0.22
Nodes (3): build_cyclone_blower(), build_drum_assembly(), build_winnowing_screen()

### Community 18 - "carriage.py"
Cohesion: 0.25
Nodes (5): main(), _annulus_x(), build_carriage(), spindle_seg(), _cylinder_x()

### Community 19 - "rect_bolt_positions"
Cohesion: 0.24
Nodes (4): build_aspirator_hood(), rect_bolt_positions(), build_exit_funnel(), build_funnel()

### Community 20 - "angle_beam"
Cohesion: 0.24
Nodes (4): angle_beam(), build_frame(), _belt_loop(), build_motor_mount()

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `with` to `assembly_entries`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `export_all_dxf()` (e.g. with `export_baffle_dxf()` and `export_exit_bottom_flange_dxf()`) actually correct?**
  _`export_all_dxf()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `check_geometry.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07973421926910298 - nodes in this community are weakly interconnected._
- **Should `assembly_entries` be split into smaller, more focused modules?**
  _Cohesion score 0.13852813852813853 - nodes in this community are weakly interconnected._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._