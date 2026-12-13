# Graph Report - Code-to-CAD-Mungbean-Thresher  (2026-12-13)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 251 nodes · 605 edges · 15 communities
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 20 edges (avg confidence: 0.76)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c66abac2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14

## God Nodes (most connected - your core abstractions)
1. `_new_doc()` - 15 edges
2. `export_all_dxf()` - 14 edges
3. `build_pedal_drive()` - 14 edges
4. `rect_bolt_positions()` - 13 edges
5. `main()` - 13 edges
6. `build_parts()` - 13 edges
7. `angle_beam()` - 12 edges
8. `assembly_entries()` - 12 edges
9. `_belt_loop()` - 11 edges
10. `rect_flange_bolt_positions()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `build_frame()`  [INFERRED]
  tests/check_variants.py → thresher_cad/frame.py
- `main()` --calls--> `build_engine_drive()`  [INFERRED]
  tests/check_variants.py → thresher_cad/engine_drive.py
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_geometry.py → thresher_cad/assembly.py
- `main()` --calls--> `assembly_entries()`  [INFERRED]
  tests/generate_baseline.py → thresher_cad/assembly.py
- `main()` --calls--> `build_parts()`  [INFERRED]
  tests/check_variants.py → thresher_cad/assembly.py

## Import Cycles
- None detected.

## Communities (15 total, 0 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.09
Nodes (20): build_aspirator_hood(), PartSpec, angle_beam(), exit_chute_offsets(), rect_bolt_positions(), rect_flange_bolt_positions(), to_shape(), to_shapes() (+12 more)

### Community 1 - "Community 1"
Cohesion: 0.09
Nodes (17): approx(), git_head(), interface_checks(), main(), r3(), shape_record(), static_config_checks(), git_head() (+9 more)

### Community 2 - "Community 2"
Cohesion: 0.11
Nodes (18): name, on, pull_request, push, workflow_dispatch, permissions, contents, branches (+10 more)

### Community 3 - "Community 3"
Cohesion: 0.21
Nodes (20): screen_mesh_holes(), _circle(), export_all_dxf(), export_baffle_dxf(), export_chute_panels_dxf(), export_cover_dxf(), export_deck_dxf(), export_drum_shell_dxf() (+12 more)

### Community 4 - "Community 4"
Cohesion: 0.15
Nodes (11): centre(), main(), _annulus_x(), build_carriage(), _cylinder_x(), _annulus_x(), build_pedal_drive(), _chain() (+3 more)

### Community 5 - "Community 5"
Cohesion: 0.11
Nodes (18): runs-on, steps, timeout-minutes, PYTHONPATH, jobs, build-step-files, env, name (+10 more)

### Community 6 - "Community 6"
Cohesion: 0.24
Nodes (9): build_frame(), assemble_machine(), build_entries(), assemble_machine_engine(), build_assembly_parts(), assemble_machine_pedal(), build_assembly_parts(), push_to_freecad() (+1 more)

### Community 7 - "Community 7"
Cohesion: 0.38
Nodes (3): _annulus_x(), build_bearings(), _cylinder_x()

### Community 8 - "Community 8"
Cohesion: 0.33
Nodes (5): interface, display_name, short_description, policy, allow_implicit_invocation

### Community 9 - "Community 9"
Cohesion: 0.33
Nodes (5): interface, display_name, short_description, policy, allow_implicit_invocation

### Community 10 - "Community 10"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 11 - "Community 11"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 12 - "Community 12"
Cohesion: 0.83
Nodes (3): capture(), hitl-loop.template.sh script, step()

### Community 13 - "Community 13"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 14 - "Community 14"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `Community 5` to `Community 2`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `export_all_dxf()` (e.g. with `export_baffle_dxf()` and `export_exit_bottom_flange_dxf()`) actually correct?**
  _`export_all_dxf()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.09316394434361766 - nodes in this community are weakly interconnected._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.09024390243902439 - nodes in this community are weakly interconnected._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.10837438423645321 - nodes in this community are weakly interconnected._
- **Should `Community 4` be split into smaller, more focused modules?**
  _Cohesion score 0.14736842105263157 - nodes in this community are weakly interconnected._
- **Should `Community 5` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._