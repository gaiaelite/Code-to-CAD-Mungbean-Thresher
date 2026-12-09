from ocp_vscode import show, Camera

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

    objects, names, colors = zip(*assembly_parts)

    show(
        *objects,
        names=list(names),
        colors=list(colors),
        reset_camera=Camera.RESET,
    )


if __name__ == "__main__":
    assemble_machine()