# Graph Report - Code-to-CAD-Mungbean-Thresher  (2026-12-15)

## Corpus Check
- 42 files · ~48,578 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: .csv 10, (none) 3)

## Summary
- 272 nodes · 616 edges · 18 communities
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.73)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7e0b838c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- guards.py
- export_bom.py
- assembly_entries
- export_dxf.py
- check_geometry.py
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
- build_bearings
- carriage.py

## God Nodes (most connected - your core abstractions)
1. `_new_doc()` - 15 edges
2. `main()` - 14 edges
3. `export_all_dxf()` - 14 edges
4. `main()` - 13 edges
5. `rect_bolt_positions()` - 13 edges
6. `build_parts()` - 13 edges
7. `assembly_entries()` - 12 edges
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
- `build_carriage()` --calls--> `angle_beam()`  [EXTRACTED]
  thresher_cad/carriage.py → thresher_cad/cq_helpers.py

## Import Cycles
- None detected.

## Communities (18 total, 0 thin omitted)

### Community 0 - "guards.py"
Cohesion: 0.35
Nodes (7): _box(), _build_belt_guard(), _build_feed_throat_grate(), build_guards(), _build_shaft_end_guard(), _mesh_panel_xy(), _mesh_panel_xz()

### Community 1 - "export_bom.py"
Cohesion: 0.09
Nodes (21): main(), read_csv(), git_head(), main(), r3(), render_markdown(), shape_record(), _apply_cost() (+13 more)

### Community 2 - "assembly_entries"
Cohesion: 0.08
Nodes (19): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+11 more)

### Community 3 - "export_dxf.py"
Cohesion: 0.28
Nodes (18): _circle(), export_all_dxf(), export_baffle_dxf(), export_chute_panels_dxf(), export_cover_dxf(), export_deck_dxf(), export_drum_shell_dxf(), export_end_ring_dxf() (+10 more)

### Community 4 - "check_geometry.py"
Cohesion: 0.20
Nodes (7): approx(), git_head(), interface_checks(), main(), r3(), shape_record(), static_config_checks()

### Community 5 - "with"
Cohesion: 0.11
Nodes (18): runs-on, steps, timeout-minutes, PYTHONPATH, jobs, build-step-files, env, name (+10 more)

### Community 6 - "build_parts"
Cohesion: 0.39
Nodes (4): assemble_machine(), build_entries(), push_to_freecad(), _to_rgb_float()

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
Nodes (20): build_aspirator_hood(), PartSpec, angle_beam(), exit_chute_offsets(), rect_bolt_positions(), rect_flange_bolt_positions(), screen_mesh_holes(), to_shape() (+12 more)

### Community 16 - "build_bearings"
Cohesion: 0.38
Nodes (3): _annulus_x(), build_bearings(), _cylinder_x()

### Community 18 - "carriage.py"
Cohesion: 0.25
Nodes (5): main(), _annulus_x(), build_carriage(), spindle_seg(), _cylinder_x()

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `with` to `assembly_entries`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Should `export_bom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08599033816425121 - nodes in this community are weakly interconnected._
- **Should `assembly_entries` be split into smaller, more focused modules?**
  _Cohesion score 0.08403361344537816 - nodes in this community are weakly interconnected._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `assembly.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0912568306010929 - nodes in this community are weakly interconnected._