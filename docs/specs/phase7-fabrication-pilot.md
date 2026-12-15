# Spec: Phase 7 — Fabrication detailing pilot (covers, bearings, drive & winnowing interfaces)

Status: **implemented** — synthesized from grilling rounds 1–3 (2026-12-13,
owner approved Q1–Q13, then Q14–Q17 and the reversed-bike direction).
Amendments 1–15 below are the chronological decision record; where an early
proposal was superseded (outrigger UCP210 → UCF210 flange option C, deck/wall
thinning details, carriage integration), the later amendment governs. Living
documentation is `README.md` + `AGENTS.md` + generated `docs/bom.md`; this file
is the decision history.
Publication: repo file for now — issue-tracker setup (`/setup-matt-pocock-skills`,
triage labels) is not yet configured; migrate to the tracker when it is.

## Problem Statement

As a fabricator/owner, I have a parametric CAD model that is geometrically valid
but not yet buildable: sheet thicknesses are placeholders (10 mm walls/exit chute),
there are no fastener holes or flanges except the motor slots, materials are
unspecified, the drum end covers have nothing to bolt to, and the pillow blocks are
bespoke idealised housings instead of purchasable units. The drive assumes one
electric motor, and there is no winnowing screen. I cannot yet hand this package
to a workshop, repeat the build, or prepare it for small-batch production.

## Solution

Detail the model for fabrication, starting with a pilot subsystem (drum end
covers + shaft bearings) that establishes the fastener standard, joint philosophy,
and thickness rationalisation everything else reuses. Define — at interface level —
the variable prime-mover drive bay (motor / pedal-bicycle / engine) and the new
static winnowing screen, so their detailed CAD can follow as separate specs.
The machine remains a mild-steel prototype designed from the start for
repeatable batch production: bolted joints, standard stock, standard fasteners,
laser-cut flat patterns.

## User Stories

1. As the owner, I want end covers bolted to welded drum end rings, so that the
   drum can be opened for cleaning and seal replacement without cutting welds.
2. As the owner, I want the shaft supported by bought standard 50 mm pillow-block
   units, so that bearings are replaceable spares instead of bespoke fabrications.
3. As a fabricator, I want every bolted joint modelled with its holes, so that
   parts arrive from cutting/drilling already fitting together.
4. As a fabricator, I want standard stock thicknesses only, so that I can buy
   sheet/plate without special orders.
5. As a fabricator, I want DXF laser-cut outlines for flat parts, so that panels
   and covers can be cut directly from the CAD.
6. As a maintainer, I want one metric fastener assortment (M6/M8/M12/M16 where
   bought units require it), so that a single toolbox services the whole machine.
7. As the owner, I want the same witnesses on every joint — flange, bolt circle,
   hole size — so that the second, tenth, and hundredth machine assemble identically.
8. As the owner (batch preparation), I want removable assemblies bolted and only
   permanent structure welded, so that production assembly is repeatable and
   serviceable.
9. As an operator in a pedal-powered setting, I want a bicycle-drivetrain variant
   that docks onto the same shaft interface, so that the thresher works without grid power.
10. As an operator with an engine, I want a gasoline/diesel variant on the same
    drive interface, so that prime mover choice does not redesign the machine.
11. As an operator with grid power, I want the existing electric motor variant
    retained and refined, so that the current design remains the baseline.
12. As a user cleaning threshed mung beans, I want a winnowing screen that lets
    beans fall through while airflow carries husks to the cyclone, so that the
    output needs less hand sorting.
13. As a maintainer, I want the winnowing screen removable without tools beyond
    the standard fasteners, so that blinding/debris can be cleared quickly.
14. As a fabricator, I want materials specified per part (mild steel, machined
    shaft steel, PTFE seals, bought bearings/motor), so that purchasing is unambiguous.
15. As the owner, I want every geometry change from detailing tracked against the
    golden geometry baseline, so that intentional changes are reviewed and
    accidental drift fails the gate.

## Implementation Decisions

- **Build target:** one-off mild-steel prototype, explicitly prepared for future
  small-batch production (repeatable bolted joints, standard stock/fasteners;
  stainless/food-grade materials deferred to the batch phase).
- **Processes:** laser/plasma cutting, MIG welding, and lathe work available; no
  brake press — sheet parts are flat laser-cut panels joined at welded/bolted
  seams and flanges, not bent sheet.
- **Joint philosophy:** bolted flanged joints for all removable assemblies
  (covers, walls, hood, funnel, cyclone top/blower mount, winnowing screen);
  welding only for permanent structure (frame, drum/cyclone body seams, motor
  bracket, end rings).
- **Fastener standard:** ISO coarse metric, zinc-plated — M6 sheet panels,
  M8 covers/mounts, M12 bearing/motor fixings, plus M16 where bought UCP210
  units require it (their Ø20 mounting slots). No special fasteners.
- **Thickness rationalisation (intentional geometry changes, golden deltas
  explained per commit):** funnel/hood/cyclone/baffles 3 mm sheet, drum shell
  2 mm perforated sheet (unchanged), walls and exit chute 10 mm plate → 3 mm
  sheet panels with flanges/stiffeners, end covers and deck 30 mm → 20 mm plate.
- **Pilot subsystem (detailed first):** drum end covers + shaft bearings.
  - Welded flat-bar end rings become the bolting flange at each drum end
    (the 2 mm shell alone cannot take cover bolts).
  - Covers bolt to the rings with 8× M8 on a Ø460 bolt circle, 20 mm plate,
    Ø55 seal bore retained.
  - Bearings are bought standard units for a 50 mm shaft — **UCP210** class
    (correcting the Q12 shorthand: UCP207 is the 35 mm size). Reference envelope:
    centre height 57.2 mm, base 206 × 60 mm, bolt-hole spacing 159 mm,
    Ø20 slots for M16 bolts, overall height 114 mm.
  - **Footprint constraint to resolve in pilot design:** a 206 mm UCP210 base
    centred at the current bearing positions overhangs the frame ends and its
    bolt holes do not land on the existing single resting bars. Proposed: move
    bearing centres outboard and weld outrigger foot plates to the frame sides,
    with support under both bolt holes per unit. (Alternative considered:
    fabricated narrow housings around bought UC210 inserts — rejected unless
    outrigger plates prove impractical, to keep bearings fully standard spares.)
  - Centre-height change 60 → 57.2 mm shifts the resting-bar height derived
    from it; frame resting bars and bearing positions update together through
    config, with the gate quantifying every delta.
- **Variable prime mover (interface defined now, variants detailed later):**
  one common right-side drive bay — the drum shaft stub carries the Ø300 driven
  pulley (belt) or an interchangeable sprocket (chain) coaxially; each prime
  mover (electric motor, pedal/bicycle-sprocket, gasoline/diesel engine) docks
  via an adapter plate to the same frame pattern, aligns to the same
  belt/chain plane, and keeps slotted tensioning. Phase 7 details the motor
  variant fully; pedal/bike and engine adapters are interface-defined here and
  CAD-detailed in follow-on specs. (Sizing note from research: literature drum
  speeds for comparable threshers span roughly 300–700 rpm depending on
  mechanism; the existing Ø75→Ø300 drive implies ≈360 rpm from a 4-pole motor.
  Variant ratios to be sized in their specs, not assumed here.)
- **Winnowing screen (new component, interface defined now):** removable framed
  inclined mesh panel spanning the exit-chute outlet in the aspirator airflow —
  beans pass through, husks are carried to the Ø200 duct — M6 bolted, static
  (gravity) in v1, oscillation deferred unless testing shows blinding.
  Starting aperture from research: mung beans ≈3–5 mm; pre-screen apertures of
  6–7 mm (beans pass, large pod/straw retained or carried over) are the
  conventional starting point — confirm by test sample before freezing.
  Detailed CAD follows the pilot as its own spec.
- **DXF deliverables:** laser-cut outlines for flat parts (pilot covers first,
  then walls/funnel/exit panels). Drum-shell flat pattern with perforations is
  deferred until the rolling method is decided.
- **Materials:** mild steel throughout (frame, panels, drum, covers), machined
  MS/EN8 shaft, PTFE rotary seals, bought bearings/motor/blower electrics;
  primer+paint exterior, bare/oiled bean-contact interiors for the prototype.
- **BOM:** follows detailing (Phase 7d) — angle cut list, sheet areas, standard
  parts with quantities — generated from the registry/config once pilot joints freeze.

## Testing Decisions

- **One seam:** the existing geometry gate (`tests/check_geometry.py` through the
  assembly registry) is the test surface — it already asserts validity, volume/
  bbox vs the golden file, interface fits (shaft/bore/seal, pulley Ø, deck
  contiguity), and static config integrity. Detailing work is verified there,
  not by new per-builder unit tests.
- Golden regeneration (`--update-golden`) only for intentional detailing changes,
  with per-part deltas explained in the commit message; the gate must go red
  before and green after each pilot step.
- Pilot-specific external checks: cover bolt circle actually lands on the end
  rings (hole positions vs ring geometry), UCP210 envelope/bore fits the shaft
  and foot plates (centres, height, bolt-hole support), DXF outlines match the
  modeled plate profiles (hole count/positions sampled).
- Visual fit check in FreeCAD after each subsystem (live watcher), as today.

## Out of Scope

- Detailed CAD for pedal/bicycle and engine prime-mover variants (interface only).
- Drum-shell flat pattern and rolling method decision.
- Winnowing-screen detailed CAD and any oscillation drive (placement/interface only).
- Stainless/food-grade materials, surface-treatment certification, batch tooling.
- Simulation (airflow, stress, shaft dynamics) unless a specific question arises.
- Electrical selection (motor rating/speed) beyond the existing placeholder motor.

## Further Notes

- Decisions Q1–Q13 were taken in grilling rounds on 2026-12-13; Q12's "UCP207"
  shorthand is corrected to the 50 mm UCP210 class above (owner to confirm at
  spec approval).
- The pilot's main open design item is the UCP210 mounting footprint
  (outrigger foot plates + relocated bearing centres) — the spec proposes the
  outrigger approach; approval of this spec approves that direction.
- Every geometry delta from thickness rationalisation (walls/exit 10→3 mm,
  covers/deck 30→20 mm, bearing centre height 60→57.2 mm, end rings added)
  will show up as an explained golden-file delta, part by part.

## Amendment — pilot bearing decision (2026-12-13, grilling Q14)

The outrigger-UCP210 proposal above was superseded by owner decision **option C**
after footprint evidence: a 206 mm UCP210 cast base centred at the
original bearing positions intersects the end covers by 25,200 mm³ per side and
the driven pulley by 10,080 mm³, and outboard centres collide with the pulley
by 207,413 mm³. Implemented instead: bought **UCF210 square-flange units**
(143×143×16 flange, 111 mm bolt square, Ø16 holes/M14 bolts, Ø115 housing,
Ø90/Ø50 UC210 insert, 54.6 total width) mounted outboard of both end walls on
200×200×10 reinforcement plates welded inside the walls, with aligned bolt
holes through flange + wall + plate. Bearings no longer sit on frame resting
bars (removed, with all `PB_*`/`RESTING_BAR_*` constants); the driven pulley
and motor drive pulley shifted +15 mm outboard (X=1060) to clear the right
bearing's insert standout (ends X=1054.6). Verified zero intersection volume
bearing-vs-pulley/seals/covers/walls/frame, and bolt-axis probes clear through
the flange+wall stack.

## Amendment 3 — deck plate thinning (2026-12-13)

`TOP_THICK` 30 → 20 mm (Q7 standard stock), propagating through the derived
`TOP_SURFACE_Z` (1530 → 1520) to its only three consumers: the deck plate
itself (−33.333% volume, bbox Z 1500–1520), the drum's square top chute
(height 280 → 270 mm, −1.391%, top still flush with deck top), and the feed
funnel (volume-identical −10 mm Z shift, still seated on the deck —
contiguity interface passes at 1520 = 1520). No other part changed.

## Amendment 4 — bolted flange joints + DXF pilot (2026-12-13)

- **Walls↔exit↔deck joint (26× M6):** Ø6.5 holes on a shared rectangular
  pattern (cq_helpers.rect_flange_bolt_positions) cut through the walls'
  bottom/top flange rings, the exit chute's top rim ring, and the deck plate.
  The Z=995 frame support-bar conflict was resolved by offset analysis: the
  angle legs sit at the perimeter edges (bottom leg Z970–975, side leg at the
  outer face), so inset-15 bolts clamp only the flange stacks and clear the
  bars. Vertical probes intersect zero material at hole centres in all three
  parts. Golden deltas are hole volumes only (deck −0.173%, walls −0.082%,
  exit −0.052%).
- **Funnel base flange:** 600×600×3 ring bolted to the deck with 8× M6 on a
  544 mm square pattern (matching deck holes); funnel +20.443%.
- **Hood↔exit bottom joint:** exit chute gained a 546×246×3 bottom flange
  stacking on the hood's existing top flange, both drilled 8× M6 on a
  523×223 pattern (exit +1.905%, hood −0.096% holes only).
- **DXF flat patterns:** `dxf/EndCovers_6mm_Seal68_2x.dxf` (Ø540/Ø68/Ø55/8×Ø9
  PCD510, qty 2) and `dxf/SurfaceTop_Punched.dxf` (outline + cutout + 34
  holes) generated by `export_dxf.py` (ezdxf, mm). Wall/exit folded-sheet
  DXFs deferred — those parts are assemblies of panels in the model, not
  single flat profiles.

## Amendment 2 — sheet subsystem (walls + exit chute, 2026-12-13)

Walls and exit chute thinned from 10 mm plate to **3 mm sheet** (standard stock,
Q7); part renamed `ExternalWalls_3mm`. Walls gained welded bottom/top inward
flange rings (30 mm wide, 3 mm; bottom at Z=1000–1003, top at Z=1497–1500
meeting the deck underside — restoring the old top-bar notch's 1490 mm top),
and the exit chute gained a matching top rim ring (940×690 opening) so the
two flange faces stack at Z=1000. Golden deltas: walls −63.729%, exit funnel
−60.988%, both valid. **Deferred detail:** the inter-flange bolt-hole pattern
(24× M6 proposed in design) must be co-designed with the frame chute-support
bars at Z=995, whose angle legs occupy the same perimeter band — do not drill
the flanges until that conflict is resolved. (Resolved in Amendment 4.)

## Amendment 5 — winnowing screen detailed CAD (2026-12-13)

New 18th part `WinnowingScreen_500x200`: static inclined (30°) framed panel
inside the aspirator hood, front edge at the Z=600 exit outlet sloping
down/back toward the duct (496 wide × 222 slope length after a 231→222
trim so the front top corner clears the exit flange/inner wall; residual
12.5 mm³ grazing contact at the trimmed front edge). Perimeter frame bars
30×3 mm with laser-perforated mesh infill (Ø6 holes, 9 mm staggered pitch —
research starting point for 3–5 mm mung beans, to confirm by test sample).
Mounts on two inclined rails welded inside the hood side walls
(hood +7.014% with rails/holes) via 4× M6 bolts perpendicular to the panel
through the side bars; bolt probes clear both parts, zero intersection
volume vs hood. Assembly is now 18 parts (12 builders).

## Amendment 16 — carriage integrated into engine assembly (2026-12-13)

`main_assembly_engine.py` now includes the carriage trio (22 parts total),
matching the main assembly. Measured fit: subframe and jack stands clear all
engine parts (0 mm³), but the right trailer wheel (top at machine Z=210)
intersects the low engine mount (332,515 mm³) and engine envelope
(204,018 mm³) — the engine sits on ground-level extension rails on the same
side as the wheel. Transport prerequisite: **remove the engine unit (and its
slotted plate) from the mount before towing with the carriage fitted**; the
rails/mounting plates remain on the frame. Raising the engine to a
frame-side platform (like the motor) would remove the clash entirely and is
the recommended follow-up if engine+carriage simultaneous fitting is wanted.

## Amendment 15 — stationary bike reversed (seat front side) (2026-12-13)

Owner direction: reverse the bicycle module so the **seat is on the front
side**. The module is mirrored about Y=835: BB moves (620,550)→(1050,550),
rear hub (1050,450)→(620,450), saddle to Y=780 (front side of the BB),
handlebar/fork toward the rear (Y=1400/1520) — the rider now faces +Y.
Chainstay geometry (430 mm) and the 5.5× ratio are unchanged; the stage-2
chain shortens (centre distance 1047→836 mm). Verified: trainer vs slim
frame 0 mm³, both chains engage, hub coaxial at the new centre, pedal
assembly runs end-to-end (20 parts).

## Amendment 14 — two-stage pedal drive via bicycle trainer (2026-12-13)

Owner clarification: the **rear bicycle hub sprocket drives the drum**, via a
detachable stationary-bicycle trainer module. The pedal variant is now
two-stage: pedals/44T chainring at the BB (620, 550) → bike chain → 16T
cluster cog on the rear hub (1050, 450) → coaxial 24T output sprocket →
drive chain → 12T drum-shaft cog — overall 5.5× (≈385 rpm at 70 rpm
cadence, verified in the variant gate). The trainer module (frame tubes,
BB pedestal, dropout plates with Ø20 bores, front stand, saddle/stem
envelopes; handlebar omitted — it fouls the frame support bar) is
floor-bolted and fully detachable; the drum cog moved to the output plane
X=1102. Pedal assembly is now 20 parts. Verified: both chains engage their
sprockets (probe intersections), hub coaxial with configured centre,
trainer clears the slim frame, ratio in band.

## Amendment 13 — slim frame for pedal/engine assemblies (2026-12-13)

The motor-only right-side frame protrusion (Section 5: legs at X=1315, tie
bars, outer cross-bar — everything beyond X=1000) is removed in the pedal and
engine operating assemblies. `build_frame(include_motor_mount=True)` keeps
the main (motor) assembly byte-identical (golden +0.000%); the variant
scripts swap in `build_frame(include_motor_mount=False)`, ending the frame
at X=1000 (−1,054,500 mm³, 34→29 solids). Verified end-to-end: both variant
scripts exit 0 and their staged frame BREPs re-import with Xmax=1000; the
main gate and variant gate still pass.

## Amendment 12 — variant main assemblies (2026-12-13)

Operating-configuration assemblies now exist as scripts alongside the motor
main assembly, reusing `main_assembly.build_entries()`/`push_to_freecad()`:
- `main_assembly_pedal.py` — 18 parts: registry base minus motor trio, driven
  pulley, and carriage trio, plus pedal crankset/stand/drum cog/chain.
  Machine rests on the floor (frame posts + pedal stand feet at Z=0).
- `main_assembly_engine.py` — 19 parts: base minus motor trio and carriage
  trio (Ø300 driven pulley retained), plus engine mount/envelope/drive
  pulley/belt.
Each pushes BREPs to its own staging folder (`freecad_live_pedal/` /
`freecad_live_engine/`, gitignored) so variant previews never overwrite the
main FreeCAD live staging. Verified end-to-end: both scripts exit 0 with
correct manifest counts/names and OCP viewer push.

## Amendment 12 — carriage integrated into main assembly (2026-12-13)

The transport carriage (Amendment 11) is now part of the main assembly as
three registry parts — `CarriageSubframe`, `TrailerWheels_457_2x`,
`JackStands_4x` — taking the assembly to **21 parts / 13 builders**.
`build_carriage()` now returns machine coordinates (geometry built in ground
coordinates, translated −350 so the subframe docks under the unlifted frame
at Z=0 and wheels/jacks extend to Z=−350), and `cq_helpers.to_shapes()`
handles dict returns so one builder can register three parts. Consequences:
main_assembly/FreeCAD manifest, STEP exports and CI counts (18→21) include
the carriage; the geometry gate covers it (golden records added), and
`check_variants.py` re-verifies it in machine coordinates (zero intersection
vs frame, saddle-hole alignment, tongue-weight band). BOM carriage rows moved
from the variant section to main bought/fabricated rows (massed total now
≈512 kg excl. wheel/motor/blower bought masses).

## Amendment 11 — transport carriage (2026-12-13, grilling Q15–Q17)

Detachable two-wheel carriage, front-towed (-Y), rigid axle, bolted subframe
(machine operates at floor level; carriage lifts it +350 mm for transport).
Placement from computed mass properties: total ≈501 kg, CG (582, 480, 1074);
axle at Y=555 (75 mm behind CG → ~31 kg tongue at the Y=-650 coupler);
Ø560 wheels at X=-120/+1120 clear frame, motor legs, and pulley.
Subframe: bearer rails bolted to frame bottom beams (new Ø13 saddle holes,
frame −0.022%), transverse axle beam, A-frame drawbar, 50 mm coupler, and
four screw jack stands for parking. The frame motor tie bar was raised
Z=25→300 for wheel clearance (pedal stand arch and engine block repositioned
to match — all variant intersections re-verified zero). Verified by the
carriage section of `tests/check_variants.py` (validity, zero intersection vs
lifted frame, saddle-hole alignment probe, tongue-weight band). Rise before
towing: jacks modeled in parked position. Mudguards/lighting/registration
for road use remain future work; farm/low-speed transport only.

## Amendment 10 — drum flat pattern + perforation spec (2026-12-13)

The drum shell's fabrication perforation is defined by DXF, not by the CAD
solid: `dxf/DrumShell_Perforated.dxf` is the developed 1570.8×750 blank
(Ø500 circumference × axial length, to be rolled) with Ø6 holes on a 10 mm
staggered pitch (8,194 holes, all inside the blank on readback), skipped in
the square-chute opening (axial 125–625 mm, within 80° of the top). The CAD
drum's Ø0.5 mesh at 25 mm pitch remains a nominal visual representation —
modeling 8k+ real perforations would blow up build time and STEP size for
no design benefit; the DXF is the fabrication truth. Beans (3–5 mm) pass
Ø6; confirm against a physical sample before batch cutting, as with the
winnowing screen mesh (also Ø6). Companion DXFs: end rings (Ø540/480,
8×Ø9 PCD510) and square-chute side/end panels (500×270, arched bottom on
the end panels). BOM drum/screen notes updated to match.

## Amendment 9 — folded-sheet DXF flat patterns (2026-12-13)

`export_dxf.py` now writes panel-by-panel laser patterns for the folded-sheet
parts, all derived from config/helper sources shared with the 3D builders:
walls front/back (980×490, qty 2) and side (730×490 with Ø55 bore + 4×Ø16,
qty 2) panels, the 1000×750 flange ring (qty 3: walls bottom/top + exit top),
bearing reinforcement plates (qty 2), exit frustum trapezoids (front/back
200→750 slant 485, sides 500→1000 slant 472, qty 2 each, butt-welded corners),
baffle plates (qty 2, top width from the shared offset solver), the exit
bottom flange ring, and the winnowing-screen mesh. The screen hole pattern
was regenerated symmetric with ≥2 mm edge margins (950 holes, all inside the
mesh edges — the previous loop let the top row break out of the plate);
screen volume +1.717% with the golden updated accordingly. Trapezoid panels
are per-panel blanks; a one-piece developed frustum net remains a possible
future refinement if a single-sheet chute is preferred.

## Amendment 7 — prime-mover variants detailed CAD (2026-12-13)

Q8/Q9 interfaces are now detailed as standalone builders (not in the main
registry — interchangeable alternatives to the motor mount, never co-built):
- **Pedal/bicycle:** crankset (Ø180 chainring + spider, Ø24 BB axle, 170 mm
  crank arms, pedal platforms) on a floor stand (bearing plates with Ø70
  housings, feet straddling the frame motor tie bar via an arch notch,
  floor-bolt pads), drum-shaft cog + adapter hub in the common drive plane,
  tangent-loop chain crank↔cog. All variant shapes intersect the frame by
  0 mm³ (stand arch clears the tie bar); crankset solids=2 (bolted sub-parts).
- **Engine:** extension rails welded to the frame right bottom beam, slotted
  mount plate (4 Y-slots for tensioning) + feet, GX-class envelope engine
  (block/tank/recoil starter), Ø20 crankshaft stub + Ø75 drive pulley in the
  common belt plane, long belt to the Ø300 driven pulley. Mount-to-frame
  overlap is only the welded mounting plates (6,000 mm³).
- Verified by `tests/check_variants.py` (16 checks: validity, coaxial/plane
  alignment, chain/belt engagement, envelope clearances), wired into CI
  after the geometry gate. Ratio sizing per prime mover (target drum speed)
  remains for the variant commissioning specs.

## Amendment 8 — BOM generation (2026-12-13)

`export_bom.py` generates `docs/bom.md` + `docs/bom.csv` (27 rows) from the
golden geometry and config: per-part material/stock/qty/finish, masses by
density from modeled volumes (main massed total ≈466 kg excluding bought
motor/blower envelopes), frame angle-bar length from volume/section
(≈25.9 m), spike count from solids, computed belt pitch lengths (motor
≈1449 mm, engine ≈2253 mm, pedal chain ≈2162 mm), fastener sets counted from
modeled hole patterns (72× M6, 26× M8, 8× M14), and pedal/engine variant-kit
rows. Regenerate after every intentional golden update; do not hand-edit.

## Amendment 6 — cyclone/blower mount bolts (2026-12-13)

- **Vortex flange joint:** Ø260×6 ring welded atop the vortex pipe, bolted
  6× M8 (Ø9 holes, PCD230) to the blower base plate — the removable
  cyclone↔blower joint. Cyclone +3.174% (ring), blower −0.019% (holes).
- **Blower base to frame:** the 440×380 base plate previously overlapped the
  rear crossbar by only a 10 mm strip and effectively floated. Two angle-bar
  support rails (X=440/760, top leg Z=1200–1205) now weld to the rear
  crossbar under the plate, with 4× M8 holes through plate + rail top legs.
  Frame +3.231% (rails+holes), bbox unchanged.
- Bolt-axis probes intersect zero material in cyclone/blower/frame at both
  patterns. Cyclone body seams and support-ear welds remain welded permanent
  structure per the joint philosophy.


## Amendment 17 — pedal/engine prototypes incubated for Phase 2 (2026-12-15)

Owner decision: the main assembly is the **electric-motor configuration only**
for now. The pedal (bicycle-trainer, Amendment 14/15) and engine (Amendment 7/16)
prime-mover prototypes are isolated — frozen — under
prototypes/phase2_variants/ for **Phase 2 prototype testing**, excluded from
CI, 	ests/check_geometry.py, docs/bom.md/.csv, and all exports. Their
PEDAL_*/ENGINE_* constants remain in config.py (gate-allowlisted) so the
frozen code still runs standalone from the archive folder; restore instructions
are in prototypes/phase2_variants/README.md. The transport carriage is NOT
part of the incubation: it stays integrated in the main assembly, with its
checks split into the active 	ests/check_carriage.py (replacing the CI
variant step). No geometry changed by this isolation — golden file untouched.


## Amendment 18 — safety guards + control enclosure (2026-12-15)

Owner decisions: guard style **D (mixed)** — fixed faces expanded-mesh lattice
on 25 mm border frame (fabrication aperture <=12 mm, S1; CAD lattice nominal
pitch 48), outer belt-service panel **solid + removable/bolted** (motor cutout,
6x M6 holes); feed throat **G3 bar grate, 6 mm clear gap** (confirmed OK);
left shaft stub cup guard; electrical controls modeled as envelope
(controls.py: front-left 400x300x150 enclosure at (300,-95,1200) with door,
disconnect lever, E-stop, glands + right-post motor disconnect). New parts:
BeltGuard_MainDrive, ShaftEndGuard_Left, FeedThroatGrate_G3,
ControlEnclosureAndDisconnects (21 -> 25 parts). Gate gains guard-clearance
interfaces (belt guard vs pulley/V-belt/motor/bracket = 0 mm3, shaft guard vs
shaft = 0, grate above deck). Golden delta additive only (existing 21 parts
+0.000%); BOM 29 rows, massed total 535.9 kg. Electrical internals/ratings
remain installation-selected (envelope model, like motor/blower).

## Amendment 19 - mungbean profile gate + TB17 drum speed (2026-12-15)

Design basis from the rrl/ research: mungbean kernel 5.3-5.7 x 4.2-4.5 mm,
pod 76-90 x 4.5-5.8 mm (PHILMECH TB17 Tables 4-5), whole-bean terminal
velocity 10.83 m/s, best threshing at 8.8-10.7 % wb. TB17 found 450 rpm the
best shelling-drum speed (97.20 % efficiency). The 75/300 mm pulleys are a
4:1 reduction, so the drum reaches 450 rpm at a 1800 rpm motor setpoint
(4-pole 60 Hz synchronous speed) via the VFD; a full-load 1750 rpm motor gives
437.5 rpm (-2.8 %), still inside TB17's 7.3-9.4 m/s tip-speed window
(spike-tip radius 175 mm -> 8.25 m/s at 450 rpm). No geometry change: the
drive ratio already meets the target. New gate tests/check_mungbean.py checks
the drum perforation (fabrication Ø6), feed-throat grate (6 mm), winnowing
screen, drum annulus, drive ratio and tip speed against the spec sheet;
DRUM_PERF_FAB_DIA/PITCH moved from export_dxf.py hard-coding into config.py.

## Amendment 20 - commercial-part geometry alignment (2026-12-15)

Owner decision: adjust the geometry so market-available parts fit, and rename
the affected registry parts.

- **Shaft seals:** standard steel-cased NBR rotary seal **50x68x8** replaces the
  PTFE envelope. End covers are 20 mm plate with a **Ø68 x 8 mm seal pocket** on
  the outer face and a **Ø55** shaft-clearance bore behind it
  (COVER_BORE_DIA=68, COVER_THROUGH_BORE_DIA=55, SEAL_WIDTH=8). Cover DXF
  now carries both bores. Renamed EndCovers_20mm_Seal68_2x and
  RotaryShaftSeals_50x68x8_2x.
- **Motor shaft:** **Ø28 mm** (1-1/8 in, commercial 3 HP 4-pole motor) instead
  of Ø24; the Ø75 drive pulley bore follows (no keyway modeled).
- **Trailer wheels:** commercial **5.70-8 (Ø457 x 148 mm)** replaces the
  Ø560 x 110 envelope (TRAILER_WHEEL_DIA=457, TRAILER_WHEEL_WIDTH=148). The
  axle drops with the wheel radius and the saddle height is derived so the
  subframe still carries the machine at CARRIAGE_LIFT. Renamed
  TrailerWheels_457_2x.

Golden geometry regenerated for the changed parts (end covers, seals, motor
unit, carriage subframe, trailer wheels); geometry gate, carriage gate,
mungbean gate and BOM cost gate all pass.

## Amendment 21 - plate down-gauge, in-house jacks, axle/hardware lines (2026-12-15)

Owner decisions:
- **Down-gauge:** end covers 20 -> 6 mm plate with a welded Ø110 x 20 boss (flush
  outer face); the Ø55 bore and Ø68 x 8 seal pocket are machined after welding,
  pilot first. The cover DXF is outline + Ø110 boss hole + 8x Ø9. The **top deck**
  is also down-gauged 20 -> 6 mm (TOP_THICK=6, TOP_SURFACE_Z=1506); edge
  stiffening is a fabrication note.
- **Jack stands:** fabricated in-house from 2 in BI pipe (outer), 1-1/4 in BI pipe
  (inner), Ø20 trapezoidal (Tr20x4) Acme rod + nut, Ø100 foot; no Wadfow units.
- **Axle:** Ø50 solid round axle beam with stepped Ø40/Ø30/Ø20 stub spindles + nuts.
- **Explicit hardware BOM lines:** keystock 14x9 (Ø50) and 8x7 (Ø28 motor shaft)
  with hub keyways modeled, Tr20x4 Acme rod/nut, and power cables/plugs sized from
  the 3 HP (2.2 kW) motor rating (input 3Cx6, drum 3Cx4, blower 3Cx2.5, VFD 3Cx4
  shielded) - re-check at motor selection.

Golden regenerated for the changed parts; geometry, carriage, mungbean and BOM
cost gates pass. BOM now 36 rows (hardware section added), massed total 438.3 kg,
fabrication cost PHP 111,378.47 at the current price book.

## Amendment 22 - B-section belt, 13 in wheels, local-market prices (2026-12-15)

Owner decisions:
- **V-belt is Section B** (17 mm top width x 11 mm deep; V_BELT_WIDTH/V_BELT_DEPTH
  in config). The computed pitch (~1449 mm) is a standard B57 (1448 mm) belt.
  Pulley grooves updated on the Ø300 and Ø75 pulleys.
- **Pulley-groove bug fixed:** the XZ workplane normal is -Y, so the groove
  profile (offset +W/2) was drawn at Y=-W/2 and revolved about Y=+W/2 - the
  groove never cut the pulley. Offsets are now negative; both pulleys are
  grooved correctly.
- **Trailer wheels are 13 in tire-and-rim sets (Ø610 x 160, 4-stud hub),
  renamed TrailerWheels_610_2x.** CARRIAGE_LIFT stays 350 mm; the axle sits
  higher and the saddle height derives to its 30 mm minimum.
- **Price book cut to local-market values:** blower ₱5,000 (3,500-6,800),
  wheels ₱2,125 ea (3,700-4,800/pair), UCF210 ₱1,000 ea (650-1,300),
  driven pulley ₱1,150, V-belt ₱345 (240-450).
Golden regenerated; geometry, carriage, mungbean and BOM cost gates pass.
Fabrication cost PHP 90,439.79 (BOM 35 rows, massed total 420.4 kg).

## Amendment 23 - three-tier development strategy (2026-12-15)

The three BOM tiers are a development ladder for the actual prototype, not
three products:
1. **Budget** (~PHP 35k) - built first and tested in the field (threshing +
   mechanically shaken screening, no carriage/cyclone/blower).
2. **Findings** - field results are tabulated and analysed (shelling
   efficiency, kernel damage, throughput, losses, bridging, wear).
3. **Standard** (~PHP 66k) - the full machine with mid-market bought units,
   revised from those findings.
4. **Premium** (~PHP 100k, tag premium-v1) - premium materials and finish,
   chosen only once the standard build proves the design.

Profiles: export_bom.py --profile {premium,standard,budget}; the budget also
drives main_assembly.py/export_step.py --profile budget and
render_views.py --profile budget --dims. All three BOMs are gated by
tests/check_bom_cost.py.

## Amendment 24 - cyclone + negative-pressure blower as the patent feature (2026-12-15)

The cyclone separator together with the negative-pressure suction blower is the
design's differentiating patent feature. It is deliberately absent from the
budget build, which is field-tested first; the standard build is the first to
carry it once the findings are analysed, and the premium build then adds premium
materials and finish. The GitHub repository is private and for developer use, so
the documentation may name the feature openly pending any filing.
