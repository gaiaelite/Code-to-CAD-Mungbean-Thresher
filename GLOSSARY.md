# Mung Bean Thresher

The shared language for the mechanical mung bean thresher and its pneumatic husk separation system: what the machine, its parts, its drive variants, and its fabrication deliverables are called, so engineering, fabrication, and public writing use the same words for the same things.

Terms in _Canonical part_ lines are identifiers from the assembly registry in `thresher_cad/assembly.py`; if a name here and the registry ever disagree, the registry governs. Dimensions and tolerances are not defined here — they live in `thresher_cad/config.py`.

## Language

### Process and material

**Mung Bean Thresher**:
A mechanical machine that separates mung beans from dry pods, husks, and dust in a sequence of feeding, threshing, discharge, and pneumatic separation stages.
_Public wording_: A machine that frees mung beans from their dry pods without beating them out by hand.
_Avoid_: Mungbean thresher in prose (the one-word spelling is kept only in canonical part names and file names)

**Mung Bean**:
The harvested crop the **Mung Bean Thresher** processes; in this project the beans are the cleaned output, and the dry pods are the input material.
_Public wording_: The beans at the end of the process, ready after the pods are opened and the husks removed.
_Also called_: munggo (local name for the crop, as used in project writing)
_Profile (rrl)_: kernel 5.3-5.7 mm long and 4.2-4.5 mm wide/thick (PHILMECH TB17, Kusapo and Kintab); mean ~4.9 mm, up to 6.4 mm at 12.8 % moisture (UPLB sheller study)

**Pod**:
The dry outer casing harvested with the beans still inside it, before **Threshing** frees them.
_Public wording_: The dried shell that has to be opened to get the beans out.
_Avoid_: Shell, pod husk
_Profile (rrl)_: 76-90 mm long and 4.5-5.8 mm across (TB17); ~82 mm x 5.6 mm and 0.83 g each (UPLB)

**Husk**:
The light remains of the **Pod** after the beans are freed, separated from the **Bean Stream** by airflow rather than by hand sorting.
_Public wording_: The light leftover material blown away from the beans.

**Bean Stream**:
The falling stream of shelled beans moving from the **Drum** through the **Exit Funnel** onto the **Winnowing Screen**, kept apart from shaft-seal dust by the **Dust Baffle** plates.
_Public wording_: The flow of cleaned beans dropping through the machine.

**Threshing**:
The mechanical stage inside the **Drum** where the **Spiked Shaft** shatters dry pods to free the beans, as distinct from manual threshing by beating pods by hand.
_Public wording_: Opening the dry pods mechanically so the beans come out.

**Winnowing**:
The separation stage where airflow carries **Husk** away while beans fall through or onto the **Winnowing Screen**, so the output needs less hand sorting.
_Public wording_: Letting the wind carry the light husks away while the heavier beans drop down.

**Pneumatic Husk Separation**:
The air-driven separation stage below the **Exit Funnel**, where a cross-flow of intake air pulls husks from the falling **Bean Stream** toward the **Cyclone Separator** while cleaned air leaves through the **Suction Blower**.
_Public wording_: Using airflow inside the machine to blow the husks away from the beans.

**Bean-to-Pod Ratio**:
The mass fraction of bean in harvested pods - 0.41-0.42 for the Philippine varieties - which sets the best possible shelling recovery.
_Public wording_: How much of the pod weight comes out as beans.

**Terminal Velocity**:
The air speed at which a component stops falling: whole bean ~10.8 m/s, **Husk** ~7.5 m/s, cracked bean ~4.3 m/s, dust and impurities ~1.3 m/s - the design basis for **Winnowing** airflow.
_Public wording_: The air speed that lifts each kind of material, so husks blow away and beans fall.

**Threshing Moisture**:
The moisture window, 8.8-10.7 % wet basis, where shelling efficiency is highest and kernel damage lowest; drier pods are more brittle, wetter kernels crush.
_Public wording_: How dry the pods should be before threshing.

**Drum Speed**:
The rotational speed of the **Drum** at its shaft. PHILMECH TB17 found 450 rpm best for mung bean shelling; this design targets 450 rpm through the 4:1 **V-Belt** drive with the **VFD** trimming the **Drive Motor** to 1800 rpm.
_Public wording_: How fast the threshing chamber spins.

**Peripheral Speed (Tip Speed)**:
The linear speed of the spike tips, pi x diameter x rpm / 60 - the size-independent way to compare drum settings (TB17 tested 7.3-9.4 m/s; this machine runs 8.25 m/s at 450 rpm).
_Public wording_: How fast the spikes move past the pods.

**VFD (Variable Frequency Drive)**:
The motor controller that trims the **Drive Motor** to its setpoint - here 1800 rpm, giving 450 rpm at the drum through the 4:1 drive (a full-load 1750 rpm motor gives 437.5 rpm).
_Public wording_: The speed control that lets the motor run at exactly the right speed.

**MOG (Material Other Than Grain)**:
Everything harvested besides the bean - stems, leaves, pod pieces - which the machine must feed and separate; combine-harvested mung bean can exceed 50 % MOG.
_Public wording_: Everything in the harvest that is not the bean.

**Post-harvest Loss**:
Crop lost, spoiled, or left unusable between harvest and final yield — through delay, damage, moisture exposure, or pods never properly threshed — the loss this machine exists to reduce.
_Public wording_: Harvest that is lost or spoiled before it can be sold or eaten.

**Smallholder**:
A farmer working a small plot of land, for whom manual processing time and harvest losses decide whether a season is profitable; the intended user of this machine.
_Public wording_: A farmer with a small farm, where every harvest hour and every lost kilo counts.

### Machine parts

**Frame**:
The angle-bar steel structure that carries the **Drum**, the **Cyclone Separator** and **Suction Blower** assembly, and the drive mount, and to which the **Carriage** bolts for transport.
_Canonical part_: `AngleBarFrame_WithBrackets`
_Public wording_: The steel stand that holds the whole machine together.
_Avoid_: Chassis

**Slim Frame**:
The variant **Frame** without the motor-only right-side protrusion, used in the pedal and engine configurations of the **Operating Assembly** in place of the default frame.
_Public wording_: The narrower stand used for the pedal- and engine-powered versions.

**Upper Deck**:
The top plate of the machine enclosure that the **Hopper** sits on and that the **External Walls** and **Exit Funnel** bolt up to.
_Canonical part_: `SurfaceTop_Punched`
_Public wording_: The flat top plate the pods are poured into.

**Hopper**:
The tapered square funnel on the **Upper Deck** where unshelled pods are loaded in, narrowing down to the feed opening above the **Drum**.
_Canonical part_: `SquareFunnel_500to700`
_Public wording_: The wide opening at the top where the pods go in.
_Avoid_: Exit funnel, funnel (alone — the **Exit Funnel** is a different part)

**Drum**:
The perforated cylinder inside the enclosure where **Threshing** happens, sealed at both ends by the **End Covers**, each carrying a **Rotary Shaft Seal**.
_Canonical part_: `DrumWithSquarePassage`
_Public wording_: The spinning chamber where the pods are broken open.
_Avoid_: Cylinder, barrel, threshing drum (legacy alias)

**Spiked Shaft**:
The rotating shaft inside the **Drum** carrying rows of spikes that shatter the dry pods, supported by the **Flange Bearing (UCF210)** units and driven through the **Driven Pulley**.
_Canonical part_: `SpikedShaft_50mm_1250Long`
_Public wording_: The spiked roller inside the chamber that breaks the pods open.
_Avoid_: Rotor, spiked rotor shaft (legacy alias)

**End Covers**:
The bolted covers closing each end of the **Drum** - 6 mm plate with a welded Ø110 boss - carrying the **Rotary Shaft Seal** in the middle so the drum can be opened for cleaning and seal replacement.
_Canonical part_: `EndCovers_6mm_Seal68_2x`
_Public wording_: The removable end panels of the threshing chamber.

**Rotary Shaft Seal**:
The standard steel-cased NBR seal (50 x 68 x 8 mm) seated in the boss of each **End Cover** where the **Spiked Shaft** passes through, keeping dust in and the bean path clean.
_Canonical part_: `RotaryShaftSeals_50x68x8_2x`
_Public wording_: The ring seal that keeps dust from leaking where the shaft comes out.

**Flange Bearing (UCF210)**:
A bought square-flange bearing unit supporting the **Spiked Shaft** outboard of the **External Walls**, mounted through the wall and a reinforcement plate.
_Canonical part_: `FlangeBearings_UCF210_2x`
_Public wording_: The standard bearing blocks that hold the spinning shaft — replaceable spare parts, not custom housings.
_Avoid_: Pillow block, pillow-block bearing, UCP210 (superseded proposals)

**External Walls**:
The enclosed upper walls of the machine that contain airborne dust during **Threshing** while shelled beans drop out below.
_Canonical part_: `ExternalWalls_3mm`
_Public wording_: The side panels that keep dust inside the machine.

**Exit Funnel**:
The tapered chute below the **Drum** through which threshed beans discharge out of the enclosure toward the **Aspirator Hood**, bolted to the **External Walls** above and the hood below.
_Canonical part_: `ExitFunnel_1000x750_to_500x200`
_Public wording_: The chute the cleaned beans slide down.
_Also called_: Exit chute (in prose)

**Dust Baffle**:
An angled plate inside the **Exit Funnel** that separates shaft-seal dust from the central **Bean Stream**.
_Public wording_: A guide plate that keeps dust out of the bean flow.

**Aspirator Hood**:
The suction hood below the **Exit Funnel** housing the **Winnowing Screen**, with a front intake that draws air across the falling beans into the duct to the **Cyclone Separator**.
_Canonical part_: `AspiratorHood_Z450_to_600`
_Public wording_: The chamber where airflow blows the husks off the falling beans.

**Winnowing Screen**:
The inclined framed Ø6 panel inside the **Aspirator Hood** that beans and pods land on. The main build keeps it static while **Pneumatic Husk Separation** airflow carries husks away; the budget build (no blower) rides it on an oscillating tray driven by a cam from the **Spiked Shaft**, with a rocker linkage and return spring.
_Canonical part_: `WinnowingScreen_500x200`
_Public wording_: The screen the beans land on while the husks are blown away.
_Avoid_: Screen mesh, mesh sheet (those name only its infill)

**Cyclone Separator**:
The rear-mounted cyclone that spins the husk-laden air so husks drop downward while cleaned air passes up to the **Suction Blower**; with the blower it forms the **Patent Feature**.
_Canonical part_: `CycloneSeparator_200mm`
_Public wording_: The round separator that catches the husks out of the air.
_Avoid_: Cyclone alone when the whole cyclone-and-blower assembly is meant, blower

**Suction Blower**:
The top-mounted bought fan unit that exhausts cleaned air from the **Cyclone Separator**, completing the suction path of **Pneumatic Husk Separation**; with the cyclone it forms the **Patent Feature**.
_Canonical part_: `SuctionBlower_200mm`
_Public wording_: The fan that pulls air through the machine and blows the husks out.
_Avoid_: Cyclone, suction fan (prose only)

**Motor Mount**:
The slotted mount on the right side of the **Frame** holding the **Drive Motor**, sliding in its slots to tension the **V-Belt**.
_Canonical part_: `MotorMountBracket`
_Public wording_: The adjustable platform the motor sits on.

**Drive Motor**:
The bought electric motor — modeled as a placeholder envelope until a unit is selected at purchase — that powers the main motor configuration through its **Drive Pulley**.
_Canonical part_: `MotorAndDrivePulley_75mm`
_Public wording_: The electric motor that powers the machine where grid power is available.
_Avoid_: Engine (the **Engine Variant** prime mover is a different machine)

**Drive Pulley**:
The small pulley on the prime mover side — on the **Drive Motor**, or on the engine in the **Engine Variant** — that drives the **V-Belt** or chain.
_Canonical part_: `MotorAndDrivePulley_75mm` (motor configuration)
_Public wording_: The small wheel on the motor that turns the belt.

**Driven Pulley**:
The pulley on the **Spiked Shaft** outside the enclosure that receives the **V-Belt** (or the pedal variant's chain drive) and so receives all drive power.
_Canonical part_: `Pulley_300mmOD_Outside`
_Public wording_: The big wheel on the shaft that the belt or chain turns.

**V-Belt**:
The Section B (17 mm) belt linking the **Drive Pulley** to the **Driven Pulley** in the motor and engine configurations.
_Canonical part_: `VBelt_Drive`
_Public wording_: The belt that connects the motor to the machine.

**Keystock**:
The steel key locking a pulley to its shaft in matching keyways - 14 x 9 mm on the Ø50 drum shaft, 8 x 7 mm on the Ø28 motor shaft.
_Public wording_: The small steel bar that stops the pulley from slipping on the shaft.

### Drive variants and transport

**Prime Mover**:
Whatever powers the **Spiked Shaft** in a given configuration — electric motor, pedal bicycle drivetrain, or engine — docked onto the same drive interface so the machine itself does not change.
_Public wording_: The power source: motor, pedals, or engine.
_Avoid_: Power unit (when a specific variant is meant)

**Motor Variant**:
The main configuration of the machine, with the **Drive Motor** on the **Motor Mount** driving the **Driven Pulley** by **V-Belt**; the configuration every other variant is an alternative to.
_Public wording_: The electric-powered version of the machine.

**Standalone Adapter**:
A variant builder that docks onto the shared drive interface in place of the **Motor Mount**, deliberately not part of the main assembly registry — an interchangeable alternative, never built in alongside the motor configuration.
_Public wording_: A swap-in power attachment that replaces the motor instead of being added to it.

**Pedal Variant**:
The human-powered configuration using a **Standalone Adapter** bicycle drivetrain in place of the **Motor Mount**, so the thresher works without grid power or fuel.
_Public wording_: The pedal-powered version, worked like a bicycle.

**Bicycle Trainer**:
The detachable stationary-bicycle module of the **Pedal Variant** — a reversed bicycle drivetrain whose rear hub drives the **Driven Pulley** side of the machine through two chain stages.
_Public wording_: The bicycle mechanism bolted to the machine that a person pedals to run it.

**Engine Variant**:
The engine-powered configuration using a **Standalone Adapter** engine mount and bought engine in place of the **Motor Mount**, driving the retained **Driven Pulley** by **V-Belt**.
_Public wording_: The fuel-powered version of the machine.

**Operating Assembly**:
A complete runnable machine in one configuration — main (motor), pedal, or engine — as distinct from a **Standalone Adapter**, which is only the swappable drive part.
_Public wording_: The whole machine, built and ready to run in one power configuration.

**Carriage**:
The detachable two-wheel transport carriage bolted under the **Frame** that lifts the machine for towing between plots, parked on its **Jack Stands** when not in use.
_Canonical parts_: `CarriageSubframe`, `TrailerWheels_610_2x`, `JackStands_4x`
_Public wording_: The detachable wheels and stand that let the machine be towed from place to place.

**Trailer Wheels**:
The bought 13 in tire-and-rim sets (Ø610, 4-stud hub) of the **Carriage** that carry the machine during towing; the selected load rating is confirmed at purchase.
_Canonical part_: `TrailerWheels_610_2x`
_Public wording_: The wheels the machine is towed on.

**Jack Stands**:
The screw jacks of the **Carriage** that park the machine level during operation and are raised before towing - fabricated from 2 in and 1-¼ in BI pipe with Ø20 trapezoidal (Tr20 x 4) Acme screws.
_Canonical part_: `JackStands_4x`
_Public wording_: The legs that hold the machine steady while it runs.

### Prototype tiers

**Prototype Tier**:
One of three build levels of the same machine — **Budget Build**, **Standard Build** or **Premium Build** — used to develop the design from field findings rather than assumptions.
_Public wording_: One of the three versions we build as the design improves.

**Budget Build**:
The first, lowest-cost build (~PHP 35k), field-tested as the actual prototype: stationary, no **Carriage**, no **Cyclone Separator** or **Suction Blower**, a mechanically shaken **Winnowing Screen** and a basic **VFD (Variable Frequency Drive)**.
_Public wording_: The cheap first machine that gets tested in the field.

**Standard Build**:
The full machine (~PHP 66k) with mid-market bought units, constructed after the **Budget Build** field findings are tabulated and analysed; the first build carrying the **Patent Feature**.
_Public wording_: The complete machine built from what the field test taught us.

**Premium Build**:
The high-specification machine (~PHP 100k, tag `premium-v1`) using premium materials and bought units, chosen only once the **Standard Build** proves the design.
_Public wording_: The best-quality version, built once the design is proven.

**Patent Feature**:
The distinguishing mechanism of the design - the **Cyclone Separator** plus negative-pressure **Suction Blower** - deliberately deferred from the **Budget Build** and first carried by the **Standard Build**.
_Public wording_: The special part of the design that makes this machine different, kept out of the cheap first build.

### Adoption and financing

**Willingness to Pay (WTP)**:
The price a buyer - here a threshing-service ("toll") operator - will actually pay for the machine; the standard build is tested against a ₱68,000-95,000 upfront range.
_Public wording_: What a buyer is really willing to spend.

**Crop-Share Financing**:
A lease-to-own arrangement paid as a share of the harvest (10-12 %) instead of cash, or institutional credit through Landbank / ACEF.
_Public wording_: Paying for the machine out of the crop it helps harvest.

### Payment Configuration

**Default Payment Percentage**:
The fixed percentage (currently 5%) used to compute payments when the farmer chooses ``payment_type="percentage"``. Configured in ``thresher_cad/registration.py`` via the ``DEFAULT_PAYMENT_PERCENTAGE`` constant (change to 8, 10, etc. to adjust the default for all new registrations).

**Price per Kilogram (PHP)**:
The reference price (currently ₱60) per kilogram of cleaned mungbean used to compute cash payments from output weight and percentage. Configured via the ``PRICE_PER_KG_PHP`` constant in ``thresher_cad/registration.py``.

**Paid Output (kg)**:
The weight of cleaned mungbean the farmer pays with, computed as ``output_weight_kg × payment_percentage / 100`` (e.g. 50 kg × 5% = 2.5 kg). Stored in registrations as ``paid_output_kg``.

**Cash Payment (PHP)**:
The fixed amount the farmer pays in Philippine pesos, computed as ``paid_output_kg × price_per_kg_php`` (e.g. 2.5 kg × ₱60 = ₱150). Stored in registrations as ``payment_amount_php``.

**Paid Pods**:
The number of mungbean pods the farmer pays with, computed as ``floor(pods_requested × payment_percentage / 100)`` (e.g. 500 pods × 5% = 25 pods). Stored in registrations as ``paid_pods``.

### Fabrication and verification

**Fabrication Package**:
Everything a workshop needs to build the machine: the fabrication STEP files, laser-cut **Flat Pattern** files, and the **Bill of Materials (BOM)**.
_Public wording_: The complete set of drawings and parts list needed to build the machine locally.

**Bill of Materials (BOM)**:
The generated parts list for the machine — fabricated parts, bought units, and fastener sets with materials and quantities — regenerated from the verified geometry after every intentional change, never hand-edited.
_Public wording_: The parts list: what to make, what to buy, and how much of each.

**Fabricated Item**:
A **Bill of Materials (BOM)** part made in a workshop from standard stock (cut, welded, or machined), as distinct from a bought unit.
_Public wording_: A part made locally from steel stock.

**Bought Item**:
A **Bill of Materials (BOM)** part purchased as a standard unit — bearings, motor, blower, wheels, fasteners — modeled as an envelope until selected at purchase.
_Public wording_: A ready-made part you buy instead of making.

**Flat Pattern**:
The developed laser-cut outline of a flat part — covers, deck, wall and chute panels, drum shell, screen mesh — cut directly from the CAD, and for the **Drum** shell the fabrication truth for its perforations rather than the nominal model holes.
_Public wording_: The cutting outline sent to the laser cutter.

**Presentation Model**:
The presentation GLB export used to view and share the machine's appearance, as distinct from fabrication files.
_Public wording_: The viewable 3D model for presentations.

**Cutaway Model**:
The cutaway GLB export that shows the machine's interior stages and airflow path, as distinct from the **Presentation Model**.
_Public wording_: The 3D model cut open to show how the machine works inside.

**View Sheet**:
The four-view drawing sheet export showing the machine from four sides for reference.
_Public wording_: The four-side reference drawing.

**Canonical Part Name**:
The single official name of a part in the assembly registry, used consistently in files, exports, and the fabrication package; legacy presentation aliases are not canonical.
_Public wording_: The part's one official name, used everywhere.

**Geometry Gate**:
The regression check that every part of the machine is a valid solid matching the **Golden Geometry** and that all part interfaces fit — run before any export is trusted.
_Public wording_: The automatic check that the design still fits together as approved.

**Golden Geometry**:
The living, approved reference geometry the **Geometry Gate** compares every part against; regenerated only for intentional changes, with each part's change explained.
_Public wording_: The approved reference design the machine is checked against.
_Avoid_: Baseline (the frozen historical snapshot)

**Baseline**:
The frozen Phase 0 snapshot of the geometry at the start of fabrication detailing - a historical record, not the current reference the **Geometry Gate** uses.
_Public wording_: The original frozen snapshot from the first phase of the design.
_Avoid_: Golden geometry

**Mungbean Profile Gate**:
The check that the machine's openings and drive match the mung bean physical profile - drum perforation, feed-throat grate, winnowing screen, drum annulus, and the 450 rpm drive.
_Public wording_: The automatic check that the machine suits the bean it was built for.
