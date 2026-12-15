"""Transport-carriage gate (main electric-motor assembly).

The carriage is integrated in the main registry assembly (not a drive
variant), so its checks stay active here after the pedal/engine prototypes
were incubated into prototypes/phase2_variants/ (see that README). Asserts,
in machine coordinates (ground at Z=-350):
  - every carriage shape is a valid solid with positive volume;
  - carriage clears the frame (zero intersection);
  - saddle bolt hole aligns rail/frame;
  - tongue weight (from modeled-mass CG) sits in the stable 15-60 kg band.

Exit 0 = pass, 1 = failure. Run from the repo root:
  .\\.venv\\Scripts\\python.exe tests\\check_carriage.py
"""

import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "thresher_cad"))

import cadquery as cq  # noqa: E402
import config as cfg  # noqa: E402
from assembly import build_parts  # noqa: E402
from carriage import build_carriage  # noqa: E402

TOL = 0.6  # mm (kept for parity with the archived variant gate)


def main():
    started = time.time()
    failures = []

    def check(label, ok, detail=""):
        print(f"  [{'PASS' if ok else 'FAIL'}] {label} {detail}")
        if not ok:
            failures.append(label)

    print("Transport carriage:")
    carriage = build_carriage()
    frame_plain = build_parts(keys=["frame"])["frame"]
    for name, shape in carriage.items():
        check(f"{name} valid solid", shape.isValid() and len(shape.Solids()) >= 1
              and shape.Volume() > 0, f"vol={shape.Volume():.0f}")
        check(f"{name} clears frame (machine coords)", shape.intersect(frame_plain).Volume() == 0,
              f"intersect={shape.intersect(frame_plain).Volume():.1f} mm3")
    saddle_probe = (
        cq.Workplane("XY").workplane(offset=-15.0).center(150.0, 25.0).circle(6.0).extrude(30.0).val()
    )
    check("saddle bolt hole aligns rail/frame",
          carriage["carriage_subframe"].intersect(saddle_probe).Volume() == 0
          and frame_plain.intersect(saddle_probe).Volume() == 0)
    # Tongue load from the modeled-mass CG (Y=480, total ~501 kg excl. carriage
    # steel; recompute if geometry changes materially). Coupler at Y=-650.
    tongue = 501.0 * (cfg.CARRIAGE_AXLE_Y - 480.0) / (cfg.CARRIAGE_AXLE_Y - cfg.COUPLER_Y)
    check("tongue weight in stable 15-60 kg band", 15 <= tongue <= 60, f"~{tongue:.0f} kg")

    elapsed = time.time() - started
    if failures:
        print(f"\nCARRIAGE CHECK FAILED ({len(failures)} failure(s), {elapsed:.1f}s)")
        return 1
    print(f"\nCARRIAGE CHECK PASSED ({elapsed:.1f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
