"""Phase 7 drive-variant gate (pedal + engine adapters).

The pedal and engine drive variants are standalone builders (not part of the
main assembly registry - they are interchangeable alternatives to the motor
mount). This script builds both and asserts, through their external
interfaces only:
  - every shape is a valid solid with positive volume;
  - the drum sprocket is coaxial with the drum shaft (Y=W/2, Z=CYL_CENTER_Z)
    and sits in the common drive plane;
  - the chain/belt bands lie in that plane and actually engage their
    sprockets/pulleys (non-zero overlap with cog/chainring/pulley);
  - the engine drive pulley is centred on the configured engine shaft
    centre and its belt clears the engine envelope.

Exit 0 = pass, 1 = failure. Run from the repo root:
  .\\.venv\\Scripts\\python.exe tests\\check_variants.py
"""

import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "thresher_cad"))

import cadquery as cq  # noqa: E402
import config as cfg  # noqa: E402
from assembly import build_parts  # noqa: E402
from carriage import build_carriage  # noqa: E402
from engine_drive import build_engine_drive  # noqa: E402
from pedal_drive import build_pedal_drive  # noqa: E402

TOL = 0.6  # mm, centre-alignment tolerance


def centre(shape, axis):
    bb = shape.BoundingBox()
    lo = (bb.xmin, bb.ymin, bb.zmin)[axis]
    hi = (bb.xmax, bb.ymax, bb.zmax)[axis]
    return (lo + hi) / 2.0


def main():
    started = time.time()
    failures = []

    def check(label, ok, detail=""):
        print(f"  [{'PASS' if ok else 'FAIL'}] {label} {detail}")
        if not ok:
            failures.append(label)

    print("Pedal drive variant:")
    pedal = build_pedal_drive()
    for name, shape in pedal.items():
        check(f"{name} valid solid", shape.isValid() and len(shape.Solids()) >= 1
              and shape.Volume() > 0, f"vol={shape.Volume():.0f}")
    check("drum sprocket coaxial with drum shaft",
          abs(centre(pedal["drum_sprocket"], 1) - cfg.W / 2.0) <= TOL
          and abs(centre(pedal["drum_sprocket"], 2) - cfg.CYL_CENTER_Z) <= TOL,
          f"centre Y={centre(pedal['drum_sprocket'], 1):.1f} Z={centre(pedal['drum_sprocket'], 2):.1f}")
    chain_bb = pedal["drive_chain"].BoundingBox()
    check("chain lies in the common drive plane (X 1082-1090)",
          chain_bb.xmin >= 1080 and chain_bb.xmax <= 1092,
          f"X[{chain_bb.xmin:.0f},{chain_bb.xmax:.0f}]")
    check("chain engages drum sprocket",
          pedal["drive_chain"].intersect(pedal["drum_sprocket"]).Volume() > 0)
    check("chain engages chainring",
          pedal["drive_chain"].intersect(pedal["pedal_crankset"]).Volume() > 0)
    check("pedal stand clears crankset (bearings only)",
          pedal["pedal_crankset"].intersect(pedal["pedal_stand"]).Volume() == 0)

    print("Engine drive variant:")
    engine = build_engine_drive()
    for name, shape in engine.items():
        check(f"{name} valid solid", shape.isValid() and len(shape.Solids()) >= 1
              and shape.Volume() > 0, f"vol={shape.Volume():.0f}")
    check("engine pulley centred on engine shaft centre",
          abs(centre(engine["drive_pulley"], 1) - cfg.ENGINE_SHAFT_Y) <= TOL
          and abs(centre(engine["drive_pulley"], 2) - cfg.ENGINE_SHAFT_Z) <= TOL,
          f"centre Y={centre(engine['drive_pulley'], 1):.1f} Z={centre(engine['drive_pulley'], 2):.1f}")
    belt_bb = engine["drive_belt"].BoundingBox()
    check("belt lies in the common drive plane (X 1060-1073)",
          belt_bb.xmin >= 1058 and belt_bb.xmax <= 1075,
          f"X[{belt_bb.xmin:.0f},{belt_bb.xmax:.0f}]")
    check("belt engages engine pulley",
          engine["drive_belt"].intersect(engine["drive_pulley"]).Volume() > 0)
    check("belt clears engine envelope",
          engine["drive_belt"].intersect(engine["engine_envelope"]).Volume() == 0)

    print("Transport carriage:")
    carriage = build_carriage()
    frame_lifted = build_parts(keys=["frame"])["frame"].translate(
        cq.Vector(0, 0, cfg.CARRIAGE_LIFT)
    )
    for name, shape in carriage.items():
        check(f"{name} valid solid", shape.isValid() and len(shape.Solids()) >= 1
              and shape.Volume() > 0, f"vol={shape.Volume():.0f}")
        check(f"{name} clears lifted frame", shape.intersect(frame_lifted).Volume() == 0,
              f"intersect={shape.intersect(frame_lifted).Volume():.1f} mm3")
    saddle_probe = (
        cq.Workplane("XY").workplane(offset=335.0).center(150.0, 25.0).circle(6.0).extrude(30.0).val()
    )
    check("saddle bolt hole aligns rail/frame",
          carriage["carriage_subframe"].intersect(saddle_probe).Volume() == 0
          and frame_lifted.intersect(saddle_probe).Volume() == 0)
    # Tongue load from the modeled-mass CG (Y=480, total ~501 kg excl. carriage
    # steel; recompute if geometry changes materially). Coupler at Y=-650.
    tongue = 501.0 * (cfg.CARRIAGE_AXLE_Y - 480.0) / (cfg.CARRIAGE_AXLE_Y - cfg.COUPLER_Y)
    check("tongue weight in stable 15-60 kg band", 15 <= tongue <= 60, f"~{tongue:.0f} kg")

    elapsed = time.time() - started
    if failures:
        print(f"\nVARIANT CHECK FAILED ({len(failures)} failure(s), {elapsed:.1f}s)")
        return 1
    print(f"\nVARIANT CHECK PASSED ({elapsed:.1f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
