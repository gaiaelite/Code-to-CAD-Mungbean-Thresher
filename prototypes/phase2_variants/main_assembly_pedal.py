"""PHASE 2 PROTOTYPE — INCUBATED/FROZEN (see prototypes/phase2_variants/README.md).

Main assembly with the pedal/bicycle prime mover (Phase 7 variant).

Operating configuration: the registry machine without the motor trio
(motor bracket/unit/V-belt), without the driven pulley (replaced by the
pedal cog) and without the transport carriage (machine rests on the floor
on its frame posts, bicycle trainer feet on the floor), and with the slim
frame (no motor protrusion). The two-stage pedal drive parts from
pedal_drive.py are appended in their place: 14 base + 6 pedal = 20 parts.

Pushes BREPs to freecad_live_pedal/ in this folder (separate from the main
freecad_live/ staging) and shows the assembly in the OCP VS Code viewer if
active. Incubated for Phase 2 prototype testing: excluded from CI/main gate.
"""

import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "thresher_cad"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from frame import build_frame
from main_assembly import build_entries, push_to_freecad
from pedal_drive import build_pedal_drive

_EXCLUDE = {
    "motor_bracket", "motor_unit", "v_belt", "pulley",
    "carriage_subframe", "trailer_wheels", "jack_stands",
}

_PEDAL_PARTS = [
    ("pedal_crankset", "PedalCrankset", "steelblue"),
    ("bicycle_trainer", "BicycleTrainer", "slategray"),
    ("rear_hub", "RearHubAssembly", "goldenrod"),
    ("bike_chain", "BicycleChain", "black"),
    ("drive_chain", "PedalDriveChain", "black"),
    ("drum_sprocket", "DrumSprocket_12T", "crimson"),
]


def build_assembly_parts():
    pedal = build_pedal_drive()
    entries = build_entries(exclude=_EXCLUDE)
    # Swap in the frame without the motor-only right-side protrusion;
    # the main (motor) assembly keeps build_frame() default (with mount).
    slim_frame = build_frame(include_motor_mount=False)
    entries = [
        (slim_frame if name == "SquareTubeFrame_WithBrackets" else shape, name, color)
        for shape, name, color in entries
    ]
    entries += [(pedal[key], name, color) for key, name, color in _PEDAL_PARTS]
    return entries


def assemble_machine_pedal():
    assembly_parts = build_assembly_parts()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    push_to_freecad(assembly_parts, os.path.join(project_dir, "freecad_live_pedal"))

    try:
        from ocp_vscode import show, Camera

        objects, names, colors = zip(*assembly_parts)
        show(
            *objects,
            names=list(names),
            colors=list(colors),
            reset_camera=Camera.RESET,
        )
    except Exception:
        pass


if __name__ == "__main__":
    assemble_machine_pedal()
