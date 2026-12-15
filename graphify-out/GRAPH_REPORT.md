# Graph Report - Code-to-CAD-Mungbean-Thresher  (2026-12-15)

## Corpus Check
- 44 files · ~51,466 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: .csv 10, (none) 3)

## Summary
- 318 nodes · 721 edges · 19 communities (18 shown, 1 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.74)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f2ced52c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- guards.py
- export_bom.py
- cadquery
- export_dxf.py
- check_geometry.py
- with
- controls.py
- winnowing_screen.py
- interface
- interface
- interface
- interface
- hitl-loop.template.sh
- interface
- interface
- assembly.py
- on
- manifest.json
- render_views.py

## God Nodes (most connected - your core abstractions)
1. `main()` - 15 edges
2. `_new_doc()` - 15 edges
3. `export_all_dxf()` - 14 edges
4. `rect_bolt_positions()` - 13 edges
5. `build_parts()` - 13 edges
6. `main()` - 13 edges
7. `assembly_entries()` - 12 edges
8. `assembly_overrides()` - 11 edges
9. `rect_flange_bolt_positions()` - 11 edges
10. `angle_beam()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `build_carriage()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/carriage.py
- `main()` --calls--> `assembly_entries()`  [INFERRED]
  tests/generate_baseline.py → thresher_cad/assembly.py
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_geometry.py → thresher_cad/assembly.py
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/assembly.py
- `generate_presentation_sheet()` --calls--> `build_parts()`  [EXTRACTED]
  thresher_cad/render_views.py → thresher_cad/assembly.py

## Import Cycles
- None detected.

## Communities (19 total, 1 thin omitted)

### Community 0 - "guards.py"
Cohesion: 0.35
Nodes (7): _box(), _build_belt_guard(), _build_feed_throat_grate(), build_guards(), _build_shaft_end_guard(), _mesh_panel_xy(), _mesh_panel_xz()

### Community 1 - "export_bom.py"
Cohesion: 0.07
Nodes (23): main(), read_csv(), assembly_overrides(), budget_volume_overrides(), control_overrides(), frame_overrides(), hood_overrides(), screen_overrides() (+15 more)

### Community 2 - "cadquery"
Cohesion: 0.10
Nodes (18): name, permissions, contents, main(), assembly_entries(), build_parts(), _expected_counts(), _profile_color() (+10 more)

### Community 3 - "export_dxf.py"
Cohesion: 0.28
Nodes (18): _circle(), export_all_dxf(), export_baffle_dxf(), export_chute_panels_dxf(), export_cover_dxf(), export_deck_dxf(), export_drum_shell_dxf(), export_end_ring_dxf() (+10 more)

### Community 4 - "check_geometry.py"
Cohesion: 0.10
Nodes (13): approx(), git_head(), interface_checks(), main(), r3(), shape_record(), static_config_checks(), main() (+5 more)

### Community 5 - "with"
Cohesion: 0.11
Nodes (18): runs-on, steps, timeout-minutes, PYTHONPATH, jobs, build-step-files, env, name (+10 more)

### Community 6 - "controls.py"
Cohesion: 0.46
Nodes (5): _box(), build_budget_controls(), build_controls(), _cyl_y(), _cyl_z()

### Community 7 - "winnowing_screen.py"
Cohesion: 0.24
Nodes (6): screen_mesh_holes(), build_budget_winnowing_screen(), build_winnowing_screen(), _framed_perforated_panel(), _rod(), _screen_center_z()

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
Cohesion: 0.08
Nodes (25): build_aspirator_hood(), build_budget_aspirator_hood(), PartSpec, _annulus_x(), build_bearings(), _cylinder_x(), _annulus_x(), build_carriage() (+17 more)

### Community 16 - "on"
Cohesion: 0.40
Nodes (5): on, pull_request, push, workflow_dispatch, branches

### Community 18 - "render_views.py"
Cohesion: 0.16
Nodes (9): _annotate(), _calibrate(), _dim(), _dimensions(), add(), generate_presentation_sheet(), _path_extents(), _transform() (+1 more)

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `with` to `cadquery`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Should `export_bom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0700354609929078 - nodes in this community are weakly interconnected._
- **Should `cadquery` be split into smaller, more focused modules?**
  _Cohesion score 0.09841269841269841 - nodes in this community are weakly interconnected._
- **Should `check_geometry.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0962566844919786 - nodes in this community are weakly interconnected._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `assembly.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07800511508951406 - nodes in this community are weakly interconnected._