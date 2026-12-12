import json
import os
import cadquery as cq

from frame import build_frame
from surface_top import build_surface_top
from drum import build_drum_assembly
from bearings import build_bearings
from shaft_assembly import build_shaft_assembly
from funnel import build_funnel
from exit_funnel import build_exit_funnel
from external_walls import build_external_walls
from aspirator_hood import build_aspirator_hood
from cyclone_blower import build_cyclone_blower
from motor_mount import build_motor_mount

CSS3_RGB = {
    "steelblue": (70, 130, 180),
    "burlywood": (222, 184, 135),
    "seagreen": (46, 139, 87),
    "darkslategray": (47, 79, 79),
    "magenta": (255, 0, 255),
    "limegreen": (50, 205, 50),
    "goldenrod": (218, 165, 32),
    "crimson": (220, 20, 60),
    "coral": (255, 127, 80),
    "darkorange": (255, 140, 0),
    "slategray": (112, 128, 144),
    "teal": (0, 128, 128),
    "mediumpurple": (147, 112, 219),
    "orangered": (255, 69, 0),
    "dimgray": (105, 105, 105),
    "black": (20, 20, 20),
}


def _to_rgb_float(color_name: str) -> list[float]:
    r, g, b = CSS3_RGB.get(color_name.lower(), (180, 180, 180))
    return [round(r / 255.0, 4), round(g / 255.0, 4), round(b / 255.0, 4)]


def push_to_freecad(assembly_parts: list[tuple], out_dir: str) -> None:
    """Exports each named/colored part as a .brep and updates manifest.json last."""
    os.makedirs(out_dir, exist_ok=True)
    manifest_entries = []

    for obj, name, color in assembly_parts:
        brep_filename = f"{name}.brep"
        brep_path = os.path.join(out_dir, brep_filename)
        cq.exporters.export(obj, brep_path)
        manifest_entries.append(
            {
                "name": name,
                "file": brep_filename,
                "color": _to_rgb_float(color),
            }
        )

    # Write manifest.json last so FreeCAD only reloads after all .brep files finish writing
    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"parts": manifest_entries}, f, indent=2)

    print(f"Pushed {len(manifest_entries)} parts to FreeCAD staging folder: {out_dir}")


def assemble_machine():
    # Build all subsystems
    frame = build_frame()
    surface_top = build_surface_top()
    drum_with_passage, end_covers, shaft_seals = build_drum_assembly()
    pillow_blocks = build_bearings()
    spiked_shaft, pulley = build_shaft_assembly()
    square_funnel = build_funnel()
    exit_funnel = build_exit_funnel()
    external_walls = build_external_walls()
    aspirator_hood = build_aspirator_hood()
    cyclone, blower = build_cyclone_blower()
    motor_bracket, motor_unit, v_belt = build_motor_mount()

    # Couple each geometry object directly with its viewer name and CSS3 color
    assembly_parts = [
        (frame, "SquareTubeFrame_WithBrackets", "steelblue"),
        (surface_top, "SurfaceTop_Punched", "burlywood"),
        (drum_with_passage, "DrumWithSquarePassage", "seagreen"),
        (end_covers, "EndCovers_30mm_55Bore_2x", "darkslategray"),
        (shaft_seals, "RotaryShaftSeals_PTFE_55OD_50ID_2x", "magenta"),
        (pillow_blocks, "PillowBlockBearings_2x", "limegreen"),
        (spiked_shaft, "SpikedShaft_50mm_1250Long", "goldenrod"),
        (pulley, "Pulley_150mmOD_Outside", "crimson"),
        (square_funnel, "SquareFunnel_500to700", "coral"),
        (exit_funnel, "ExitFunnel_1000x750_to_500x200", "darkorange"),
        (external_walls, "ExternalWalls_10mm", "slategray"),
        (aspirator_hood, "AspiratorHood_Z450_to_600", "teal"),
        (cyclone, "CycloneSeparator_200mm", "mediumpurple"),
        (blower, "SuctionBlower_200mm", "orangered"),
        (motor_bracket, "MotorMountBracket", "steelblue"),
        (motor_unit, "MotorAndDrivePulley_75mm", "dimgray"),
        (v_belt, "VBelt_Drive", "black"),
    ]

    # 1. Push all 17 named & colored parts to FreeCAD
    project_dir = os.path.dirname(os.path.abspath(__file__))
    push_to_freecad(assembly_parts, os.path.join(project_dir, "freecad_live"))

    # 2. Also display in VS Code OCP CAD Viewer if active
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
    assemble_machine()