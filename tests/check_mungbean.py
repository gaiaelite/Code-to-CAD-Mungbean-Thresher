"""Mungbean design-compatibility gate.

Static (no geometry build): checks the CAD's mungbean interface values from
config.py against the physical profile measured in the rrl/ research, and
checks the belt drive against the chosen PHILMECH TB17 drum speed.

Spec sources (rrl/):
  - PHILMECH Technical Bulletin 17 (mungbean sheller):
      bean  Kusapo 5.65 x 4.17 x 4.27 mm, Kintab 5.32 x 4.29 x 4.45 mm (Table 4)
      pod   Kusapo 90.35 x 5.67 x 5.83 mm, Kintab 76.42 x 4.50 x 5.21 mm (Table 5)
      whole-bean terminal velocity 10.83 m/s; threshing at 8.8-10 % moisture
      drum speed 450 rpm gave the best shelling efficiency (97.20 %)
  - UPLB mungbean sheller thesis: kernel means ~4.9 mm long, up to 6.44 mm at
    12.8 % wb; screen 6.35 mm; cylinder-concave design.
  - Development of a Cost-Effective Mung-Bean Thresher: bulk density with pods
    109.3 kg/m3.

Exit 0 = pass, 1 = failure. Run from the repo root:
  .\\.venv\\Scripts\\python.exe tests\\check_mungbean.py
"""

import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "thresher_cad"))

import config as cfg  # noqa: E402

# --- Mungbean physical profile (mm unless noted), from rrl/ research ---------
BEAN_DIMS = {  # length, width, thickness (TB17 Table 4)
    "Kusapo": (5.65, 4.17, 4.27),
    "Kintab": (5.32, 4.29, 4.45),
}
POD_DIMS = {  # length, width, thickness (TB17 Table 5)
    "Kusapo": (90.35, 5.67, 5.83),
    "Kintab": (76.42, 4.50, 5.21),
}
BEAN_MAX_LEN = max(d[0] for d in BEAN_DIMS.values())          # 5.65
BEAN_MAX_CROSS = max(max(d[1], d[2]) for d in BEAN_DIMS.values())  # 4.45
POD_MIN_LEN = min(d[0] for d in POD_DIMS.values())            # 76.42
POD_MAX_CROSS = max(max(d[1], d[2]) for d in POD_DIMS.values())    # 5.83
UPLB_KERNEL_MAX_LEN = 6.44   # longest measured kernel (12.8 % wb)
THRESH_MOISTURE_WB = (8.8, 10.7)  # TB17 / UPLB best shelling range, %
TERMINAL_VELOCITY_WHOLE = 10.83   # m/s (TB17), cleaning-air design value

# --- Rules of thumb ---------------------------------------------------------
CLEARANCE_MIN = 1.0        # mm between a bean dimension and the opening
HAND_ENTRY_LIMIT = 8.0     # mm, max opening that blocks hands/tools
POD_WEDGE_CLEARANCE = 10.0  # mm, min annulus beyond pod thickness
SPEED_TOL_RPM = 1.0        # drum-speed arithmetic tolerance
FULL_LOAD_TOL = 0.05       # acceptable drum-speed droop at full-load rpm
# TB17 tip-speed window: Ø400 peg tip at the tested 350/450 rpm.
TB17_TIP_SPEED = (2 * math.pi * 0.200 * 350 / 60, 2 * math.pi * 0.200 * 450 / 60)


def main():
    failures = []
    warnings = []

    def check(label, ok, detail=""):
        print(f"  [{'PASS' if ok else 'FAIL'}] {label} {detail}")
        if not ok:
            failures.append(label)

    def info(label, detail):
        print(f"  [INFO] {label} {detail}")

    def warn(label, detail):
        print(f"  [WARN] {label} {detail}")
        warnings.append(label)

    print("Mungbean design compatibility (PHILMECH TB17 / UPLB):")

    # 1. Drum perforation = the kernel outlet (fabrication Ø6 in the DXF).
    check("drum perforation passes bean cross-section",
          cfg.DRUM_PERF_FAB_DIA >= BEAN_MAX_CROSS + CLEARANCE_MIN,
          f"Ø{cfg.DRUM_PERF_FAB_DIA:.1f} vs bean max {BEAN_MAX_CROSS:.2f} + {CLEARANCE_MIN:.1f}")
    check("drum perforation passes bean in any orientation",
          cfg.DRUM_PERF_FAB_DIA >= BEAN_MAX_LEN,
          f"Ø{cfg.DRUM_PERF_FAB_DIA:.1f} vs bean max length {BEAN_MAX_LEN:.2f}")
    if UPLB_KERNEL_MAX_LEN > cfg.DRUM_PERF_FAB_DIA:
        warn("long kernels at high moisture",
             f"UPLB measured up to {UPLB_KERNEL_MAX_LEN:.2f} mm at 12.8 % wb > Ø{cfg.DRUM_PERF_FAB_DIA:.1f}; "
             f"thresh at {THRESH_MOISTURE_WB[0]:.1f}-{THRESH_MOISTURE_WB[1]:.1f} % wb")
    check("unthreshed pods retained by drum perforation",
          cfg.DRUM_PERF_FAB_DIA < POD_MIN_LEN,
          f"Ø{cfg.DRUM_PERF_FAB_DIA:.1f} vs pod min length {POD_MIN_LEN:.2f}")

    # 2. Feed-throat grate (G3, 6 mm clear gap).
    check("feed grate admits pods",
          cfg.FEED_GRATE_GAP >= POD_MAX_CROSS,
          f"gap {cfg.FEED_GRATE_GAP:.1f} vs pod max cross-section {POD_MAX_CROSS:.2f}")
    if cfg.FEED_GRATE_GAP - POD_MAX_CROSS < CLEARANCE_MIN:
        warn("feed grate margin is tight",
             f"{cfg.FEED_GRATE_GAP - POD_MAX_CROSS:.2f} mm over the largest pod; rake if pods bridge")
    check("feed grate blocks hand/tool entry",
          cfg.FEED_GRATE_GAP <= HAND_ENTRY_LIMIT,
          f"gap {cfg.FEED_GRATE_GAP:.1f} <= {HAND_ENTRY_LIMIT:.1f}")

    # 3. Winnowing screen also passes kernels.
    check("winnowing screen passes beans",
          cfg.SCREEN_HOLE_DIA >= BEAN_MAX_CROSS + CLEARANCE_MIN,
          f"Ø{cfg.SCREEN_HOLE_DIA:.1f} vs bean max {BEAN_MAX_CROSS:.2f} + {CLEARANCE_MIN:.1f}")

    # 4. Drum annulus: spike tip to drum inner wall must not wedge pods.
    tip_r = cfg.SHAFT_R + cfg.SPIKE_LEN
    drum_inner_r = cfg.CYL_DIA / 2.0 - cfg.CYL_WALL
    check("drum annulus clears pods (no wedging)",
          drum_inner_r - tip_r >= POD_MAX_CROSS + POD_WEDGE_CLEARANCE,
          f"annulus {drum_inner_r - tip_r:.1f} vs pod {POD_MAX_CROSS:.2f} + {POD_WEDGE_CLEARANCE:.1f}")

    # 5. Belt drive vs the TB17 drum-speed choice (450 rpm via VFD).
    check("drive ratio x target == motor setpoint",
          abs(cfg.DRIVE_RATIO * cfg.DRUM_TARGET_RPM - cfg.MOTOR_RPM) <= SPEED_TOL_RPM,
          f"{cfg.DRIVE_RATIO:.2f} x {cfg.DRUM_TARGET_RPM:.0f} = "
          f"{cfg.DRIVE_RATIO * cfg.DRUM_TARGET_RPM:.1f} rpm vs motor {cfg.MOTOR_RPM:.0f}")
    drum_full_load = cfg.MOTOR_RPM_FULL_LOAD / cfg.DRIVE_RATIO
    check("full-load speed keeps drum within tolerance of TB17 target",
          abs(drum_full_load - cfg.DRUM_TARGET_RPM) / cfg.DRUM_TARGET_RPM <= FULL_LOAD_TOL,
          f"{drum_full_load:.1f} rpm at {cfg.MOTOR_RPM_FULL_LOAD:.0f} rpm motor "
          f"({(drum_full_load - cfg.DRUM_TARGET_RPM) / cfg.DRUM_TARGET_RPM * 100:+.1f} %)")
    tip_speed = 2 * math.pi * (tip_r / 1000.0) * cfg.DRUM_TARGET_RPM / 60
    check("spike-tip speed inside TB17 tested window",
          TB17_TIP_SPEED[0] <= tip_speed <= TB17_TIP_SPEED[1],
          f"{tip_speed:.2f} m/s at {cfg.DRUM_TARGET_RPM:.0f} rpm "
          f"(TB17 {TB17_TIP_SPEED[0]:.2f}-{TB17_TIP_SPEED[1]:.2f} m/s)")

    print("\n  Reference values:")
    info("threshing moisture (wb)", f"{THRESH_MOISTURE_WB[0]:.1f}-{THRESH_MOISTURE_WB[1]:.1f} %")
    info("whole-bean terminal velocity", f"{TERMINAL_VELOCITY_WHOLE:.2f} m/s (cleaning air)")
    info("drum speed range",
         f"VFD 35-60 Hz -> ~{cfg.DRUM_TARGET_RPM * 35 / 60:.0f}-{cfg.DRUM_TARGET_RPM:.0f} rpm "
         f"(350 rpm at ~46.7 Hz; 60 Hz = 450 rpm)")
    info("drum shell speed at target", f"{math.pi * cfg.CYL_DIA / 1000.0 * cfg.DRUM_TARGET_RPM / 60:.2f} m/s")
    info("bean sizes (L x W x T)",
         "; ".join(f"{k} {v[0]:.2f} x {v[1]:.2f} x {v[2]:.2f}" for k, v in BEAN_DIMS.items()))
    info("pod sizes (L x W x T)",
         "; ".join(f"{k} {v[0]:.2f} x {v[1]:.2f} x {v[2]:.2f}" for k, v in POD_DIMS.items()))

    if failures:
        print(f"\nMUNGBEAN CHECK FAILED ({len(failures)} failure(s), {len(warnings)} warning(s))")
        return 1
    print(f"\nMUNGBEAN CHECK PASSED ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
