# ==========================================
# SHARED SYSTEM PARAMETERS (in millimeters)
# ==========================================

# Frame & Surface Top
L = 1000.0             # Length (X) = 1.0 m
W = 750.0              # Width  (Y) = 0.75 m
H = 1500.0             # Frame Height (Z) = 1.5 m
T = 10.0               # Small member width / placement offset = 10 mm
ANGLE_LEG = 50.0       # Angle bar leg width (frame/motor members)
ANGLE_THICK = 5.0      # Angle bar leg thickness = 5 mm
TOP_THICK = 70.0       # Surface top thickness = 6 mm plate (down-gauged from 20 mm)
CUTOUT_SIZE = 500.0    # Center square cutout = 500 x 500 mm

# Top Chute & Funnel
CHUTE_W = 500.0
CHUTE_THICK = 2.0
FUNNEL_BASE_W = 500.0
FUNNEL_TOP_W = 700.0
FUNNEL_H = 200.0
FUNNEL_THICK = 3.0

# Threshing Drum, Covers & Seals
CYL_DIA = 500.0
CYL_WALL = 2.0
CYL_LEN = 750.0
CYL_CENTER_Z = 1180.0       # Reduced to give 50mm gap between deck bottom and drum top
COVER_THICK = 6.0       # End-cover plate (down-gauged from 20 mm; boss carries the seal)
COVER_BOSS_OD = 110.0   # Welded shaft/seal boss outside diameter
COVER_BOSS_LEN = 20.0   # Boss length, flush with the cover outer face
COVER_BORE_DIA = 68.0        # Seal pocket bore (standard 50x68x8 rotary seal)
COVER_THROUGH_BORE_DIA = 55.0  # Shaft clearance behind the seal
SEAL_WIDTH = 8.0            # Seal axial width = pocket depth
END_RING_OD = 540.0      # Welded drum end-ring flange (pilot joint, Phase 7)
END_RING_ID = 480.0
END_RING_THICK = 6.0
COVER_BOLT_PCD = 510.0   # 8x M8 clearance holes through cover + end ring
COVER_BOLT_HOLE_DIA = 9.0
COVER_BOLT_COUNT = 8
HOLE_DIA = 0.5
HOLE_PITCH = 25.0      # Keep >= 15 mm for fast rendering
DRUM_PERF_FAB_DIA = 6.0    # Fabrication perforation in the DXF flat pattern (CAD mesh above is nominal)
DRUM_PERF_FAB_PITCH = 10.0  # Staggered fabrication pitch, mm

# Shaft, Spikes & Pulley
SHAFT_DIA = 50.0
SEAL_CLEARANCE = 0.15
SHAFT_LEN = 1250.0
SPIKE_LEN = 150.0
SPIKE_DIA = 5.0
SPIKE_ROWS = 6
SPIKE_SPACING = 100.0
SPIKE_MARGIN = 75.0
PULLEY_OD = 300.0
PULLEY_THICK = 25.0

# UCF210 Flange Bearings & End-Wall Reinforcement (Phase 7 pilot, option C)
UCF_FLANGE_SIZE = 143.0
UCF_FLANGE_THICK = 16.0
UCF_BOLT_SPACING = 111.0   # Square pattern, M14 bolts in Ø16 holes
UCF_BOLT_HOLE_DIA = 16.0
UCF_HOUSING_OD = 115.0
UCF_HOUSING_WIDTH = 39.5
UCF_TOTAL_WIDTH = 54.6     # Flange back face to inner-ring front face
UCF_INSERT_OD = 90.0       # UC210 insert outer diameter
UCF_INSERT_WIDTH = 51.6    # UC210 insert width along shaft
BEARING_PLATE_SIZE = 200.0    # Reinforcement plate on inner end-wall faces
BEARING_PLATE_THICK = 10.0

# ==========================================
# DERIVED INTERFACE CONSTANTS (Do not edit)
# ==========================================
TOP_SURFACE_Z = H + TOP_THICK
CYL_START_X = (L - CYL_LEN) / 2.0
CYL_END_X = CYL_START_X + CYL_LEN
SHAFT_R = SHAFT_DIA / 2.0

# Tapered Exit Chute (Full Frame Coverage)
EXIT_CHUTE_TOP_OUT_X = 1000.0
EXIT_CHUTE_TOP_OUT_Y = 750.0
EXIT_CHUTE_BOT_X = 500.0
EXIT_CHUTE_BOT_Y = 200.0
EXIT_CHUTE_THICK = 3.0
SHEET_FLANGE_WIDTH = 30.0  # Inward flange/stiffener ring width (walls + exit chute)
FLANGE_BOLT_HOLE_DIA = 6.5  # M6 clearance holes in the 1000x750 flange rings
FUNNEL_FLANGE_SIZE = 600.0  # Feed funnel base flange plate (square, bolted to deck)
EXIT_CHUTE_H = 400.0

BAFFLE_LEFT_TOP_X = 125.0
BAFFLE_LEFT_BOT_X = 280.0
BAFFLE_RIGHT_TOP_X = 875.0
BAFFLE_RIGHT_BOT_X = 720.0
BAFFLE_THICK = 3.0
CHUTE_SUPPORT_Z = 995.0  # Z of the perimeter support bars under the exit chute

# Upper Frame External Walls (Z = 1000 to 1500 mm)
WALL_PANEL_THICK = 3.0
WALL_SHAFT_BORE_DIA = 55.0

# Winnowing Screen (static inclined panel inside aspirator hood, Phase 7)
SCREEN_PANEL_W = 496.0     # Overall panel width (fits hood 500 mm inner width)
SCREEN_SLOPE_LEN = 222.0   # Panel length along the 30-degree slope (front edge clears exit flange + inner wall)
SCREEN_ANGLE_DEG = 30.0
SCREEN_FRAME_W = 30.0      # Perimeter frame bar width
SCREEN_MESH_THICK = 3.0
SCREEN_HOLE_DIA = 6.0      # Mung beans are ~3-5 mm; 6 mm holes pass beans
SCREEN_HOLE_PITCH = 9.0
SCREEN_RAIL_W = 36.0       # Inclined support rails welded inside hood walls
SCREEN_RAIL_THICK = 4.0

# Aspirator Hood & Back Cyclone Brackets
ASPIRATOR_X = 500.0
ASPIRATOR_Y = 200.0
ASPIRATOR_H = 150.0
ASPIRATOR_THICK = 3.0
BLOWER_DUCT_OD = 200.0
BLOWER_COLLAR_LEN = 60.0
CYCLONE_ARM_LEN = 450.0
CYCLONE_ARM_Z = [500.0, 1200.0]

# Cyclone Separator & 200 mm Blower
CYCLONE_WALL_THICK = 3.0
CYCLONE_OD = 400.0
CYCLONE_CYL_H = 280.0
CYCLONE_CONE_H = 260.0
CYCLONE_SPOUT_OD = 100.0
CYCLONE_SPOUT_H = 50.0
BLOWER_FLANGE_PCD = 230.0   # 6x M8 vortex-pipe top flange to blower base plate
BLOWER_FLANGE_THICK = 6.0
BLOWER_RAIL_XS = [440.0, 760.0]     # Frame support rails under blower base plate
BLOWER_MOUNT_YS = [820.0, 1120.0]   # Blower base mounting-bolt Y positions (M8)

# ARCHIVED Phase 2 prototype constants (incubated in prototypes/phase2_variants/;
# NOT used by the main electric-motor assembly; allowlisted in the geometry gate).
# Pedal / Bicycle Drive Variant (Phase 7): detachable stationary-bike module,
# two-stage chain drive (crank -> rear hub cluster -> output sprocket -> drum cog)
PEDAL_BB_Y = 1050.0        # Bottom-bracket (crank axle) centre, global Y (bike reversed: faces +Y)
PEDAL_BB_Z = 550.0
PEDAL_HUB_Y = 620.0        # Rear hub axle centre, global Y (430 mm in front of BB)
PEDAL_HUB_Z = 450.0
PEDAL_CHAIN_RING_OD = 180.0  # 44T bicycle chainring nominal pitch diameter
PEDAL_CHAIN_RING_TEETH = 44
PEDAL_CLUSTER_TEETH = 16   # Rear-hub cluster cog driven by the bike chain
PEDAL_OUTPUT_TEETH = 24    # Hub output sprocket driving the drum chain
PEDAL_COG_OD = 56.0          # Drum-shaft cog (~12T with teeth envelope)
PEDAL_CRANK_ARM = 170.0      # Standard bicycle crank arm length

# Engine Drive Variant (Phase 7, archived Phase 2 prototype — see above)
ENGINE_SHAFT_Y = 460.0     # Engine crankshaft centre (global Y; shaft along X)
ENGINE_SHAFT_Z = 430.0

# Transport Carriage (Phase 7, option C: detachable, front-towed)
CARRIAGE_LIFT = 350.0        # Machine lift height on carriage (frame bottom Z)
CARRIAGE_AXLE_Y = 555.0      # Axle centre Y (75 mm behind CG Y=480 -> tongue load)
CARRIAGE_SADDLE_XS = [150.0, 850.0]  # Bearer-rail X positions (bolt into frame bottom beams)
TRAILER_WHEEL_DIA = 610.0    # Commercial 13 in tire-and-rim set (6.00-13)
TRAILER_WHEEL_WIDTH = 160.0
COUPLER_Y = -650.0           # 50 mm ball coupler centre (ground frame)
COUPLER_Z = 350.0

# Motor Mount & Drive
MOTOR_PLAT_X = 340.0
MOTOR_PLAT_Y = 350.0
MOTOR_PLAT_Z = 720.0
MOTOR_PLATE_THICK = 6.0
MOTOR_CENTER_Y = 435.0
MOTOR_SHAFT_Z = 840.0
DRIVE_PULLEY_OD = 75.0
V_BELT_WIDTH = 9.7   # SPZ belt top width
V_BELT_DEPTH = 8.0   # SPZ belt height = pulley groove depth

# Drive speeds: PHILMECH Technical Bulletin 17 found 450 rpm the preferred
# mungbean shelling-drum speed. The 75/300 mm pulleys give a 4:1 reduction,
# so a 4-pole 60 Hz motor at its 1800 rpm synchronous speed drives 450 rpm
# (VFD setpoint; a full-load 1750 rpm motor gives 437.5 rpm, within TB17's window).
MOTOR_RPM = 1800.0           # 4-pole 60 Hz synchronous speed (VFD setpoint)
MOTOR_RPM_FULL_LOAD = 1750.0  # Typical 4-pole induction-motor full-load speed
MOTOR_POWER_KW = 1.5        # 2 HP inverter-duty motor (VFD 1.5-2.2 kW)
DRUM_TARGET_RPM = 450.0      # TB17 preferred shelling-drum speed
DRIVE_RATIO = PULLEY_OD / DRIVE_PULLEY_OD  # 4:1 reduction
DRUM_RPM = MOTOR_RPM / DRIVE_RATIO         # 450 rpm at the synchronous setpoint

# Safety Guards (owner decisions: style D mixed mesh/solid, S1 belt aperture,
# G3 feed-throat bar grate 6 mm gap, removable solid belt-service panel)
GUARD_FRAME_W = 25.0         # Guard panel border/frame bar width
GUARD_PANEL_THICK = 4.0      # Mesh lattice / solid panel thickness
GUARD_MESH_APERTURE = 12.0   # FABRICATION expanded-mesh aperture max (S1, <=12 mm);
                             # CAD lattice pitch is 4x this (nominal, like drum mesh)
GUARD_MESH_BAR = 6.0         # CAD lattice bar width
GUARD_BELT_X0 = 1040.0       # Belt guard envelope (clears 300/75 mm pulleys + V-belt)
GUARD_BELT_X1 = 1140.0
GUARD_BELT_Y0 = 195.0
GUARD_BELT_Y1 = 625.0
GUARD_BELT_Z0 = 755.0
GUARD_BELT_Z1 = 1425.0
GUARD_SHAFT_END_X = -155.0   # Left shaft-end cup: closed end / open (bearing) end X
GUARD_SHAFT_OPEN_X = -62.0
GUARD_SHAFT_OD = 120.0       # Cup outside diameter (shaft stub Ø50 + clearance)
FEED_GRATE_GAP = 6.0         # G3: clear gap between grate bars (pods pass, hands/tools blocked)
FEED_GRATE_BAR_W = 6.0       # Grate bar width (Y); pitch = gap + bar width
FEED_GRATE_Z = 1609.0        # Grate underside Z (inside funnel, above deck top Z=1570)

# Electrical Controls (envelope model: front-left enclosure + motor disconnect)
CONTROL_ENC_W = 400.0        # Main enclosure size (X x Y-depth x Z-height)
CONTROL_ENC_D = 150.0
CONTROL_ENC_H = 300.0
CONTROL_ENC_CX = 300.0       # Enclosure centre (front-left post, door facing -Y)
CONTROL_ENC_CY = -95.0
CONTROL_ENC_CZ = 1200.0
