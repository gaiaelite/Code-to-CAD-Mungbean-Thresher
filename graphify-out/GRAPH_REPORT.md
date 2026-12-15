# Graph Report - Code-to-CAD-Mungbean-Thresher  (2026-12-15)

## Corpus Check
- 44 files · ~53,947 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: .csv 14, (none) 3)

## Summary
- 319 nodes · 724 edges · 19 communities (17 shown, 2 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.74)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9427896c`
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
- carriage.py
- interface
- interface
- interface
- interface
- hitl-loop.template.sh
- interface
- interface
- assembly.py
- main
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
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/assembly.py
- `main()` --calls--> `assembly_entries()`  [INFERRED]
  tests/generate_baseline.py → thresher_cad/assembly.py
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_geometry.py → thresher_cad/assembly.py
- `main()` --calls--> `build_carriage()`  [INFERRED]
  tests/check_carriage.py → thresher_cad/carriage.py
- `frame_overrides()` --calls--> `build_frame()`  [EXTRACTED]
  thresher_cad/budget_profile.py → thresher_cad/frame.py

## Import Cycles
- None detected.

## Communities (19 total, 2 thin omitted)

### Community 0 - "guards.py"
Cohesion: 0.35
Nodes (7): _box(), _build_belt_guard(), _build_feed_throat_grate(), build_guards(), _build_shaft_end_guard(), _mesh_panel_xy(), _mesh_panel_xz()

### Community 1 - "export_bom.py"
Cohesion: 0.07
Nodes (23): check_profile(), main(), read_csv(), assembly_overrides(), budget_volume_overrides(), control_overrides(), frame_overrides(), hood_overrides() (+15 more)

### Community 2 - "cadquery"
Cohesion: 0.09
Nodes (22): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+14 more)

### Community 3 - "export_dxf.py"
Cohesion: 0.14
Nodes (26): exit_chute_offsets(), rect_bolt_positions(), rect_flange_bolt_positions(), screen_mesh_holes(), to_shape(), to_shapes(), build_exit_funnel(), _circle() (+18 more)

### Community 4 - "check_geometry.py"
Cohesion: 0.13
Nodes (12): approx(), git_head(), interface_checks(), main(), r3(), shape_record(), static_config_checks(), git_head() (+4 more)

### Community 5 - "with"
Cohesion: 0.11
Nodes (18): runs-on, steps, timeout-minutes, PYTHONPATH, jobs, build-step-files, env, name (+10 more)

### Community 6 - "controls.py"
Cohesion: 0.46
Nodes (5): _box(), build_budget_controls(), build_controls(), _cyl_y(), _cyl_z()

### Community 7 - "carriage.py"
Cohesion: 0.25
Nodes (5): main(), _annulus_x(), build_carriage(), spindle_seg(), _cylinder_x()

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
Nodes (20): build_aspirator_hood(), build_budget_aspirator_hood(), PartSpec, _annulus_x(), build_bearings(), _cylinder_x(), angle_beam(), build_cyclone_blower() (+12 more)

### Community 18 - "render_views.py"
Cohesion: 0.16
Nodes (9): _annotate(), _calibrate(), _dim(), _dimensions(), add(), generate_presentation_sheet(), _path_extents(), _transform() (+1 more)

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `with` to `cadquery`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Should `export_bom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06901960784313725 - nodes in this community are weakly interconnected._
- **Should `cadquery` be split into smaller, more focused modules?**
  _Cohesion score 0.09206349206349207 - nodes in this community are weakly interconnected._
- **Should `export_dxf.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13588850174216027 - nodes in this community are weakly interconnected._
- **Should `check_geometry.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13105413105413105 - nodes in this community are weakly interconnected._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `assembly.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07832080200501253 - nodes in this community are weakly interconnected._