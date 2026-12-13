"""Main assembly with the gasoline/diesel engine prime mover (Phase 7 variant).

Operating configuration: the registry machine without the motor trio
(motor bracket/unit/V-belt) and without the transport carriage (machine
rests on the floor on its frame posts, engine mount rails on the floor).
The Ø300 driven pulley stays (the engine belt drives it, same belt plane);
engine parts from engine_drive.py are appended: 15 base + 4 engine = 19 parts.

Pushes BREPs to freecad_live_engine/ (separate from the main freecad_live/
staging) and shows the assembly in the OCP VS Code viewer if active.
"""

import os

from engine_drive import build_engine_drive
from frame import build_frame
from main_assembly import build_entries, push_to_freecad

_EXCLUDE = {
    "motor_bracket", "motor_unit", "v_belt",
    "carriage_subframe", "trailer_wheels", "jack_stands",
}

_ENGINE_PARTS = [
    ("engine_mount", "EngineMount", "steelblue"),
    ("engine_envelope", "EngineEnvelopeGX", "darkorange"),
    ("drive_pulley", "EngineDrivePulley_75mm", "crimson"),
    ("drive_belt", "EngineVBelt", "black"),
]


def build_assembly_parts():
    engine = build_engine_drive()
    entries = build_entries(exclude=_EXCLUDE)
    # Swap in the frame without the motor-only right-side protrusion;
    # the main (motor) assembly keeps build_frame() default (with mount).
    slim_frame = build_frame(include_motor_mount=False)
    entries = [
        (slim_frame if name == "SquareTubeFrame_WithBrackets" else shape, name, color)
        for shape, name, color in entries
    ]
    entries += [(engine[key], name, color) for key, name, color in _ENGINE_PARTS]
    return entries


def assemble_machine_engine():
    assembly_parts = build_assembly_parts()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    push_to_freecad(assembly_parts, os.path.join(project_dir, "freecad_live_engine"))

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
    assemble_machine_engine()
