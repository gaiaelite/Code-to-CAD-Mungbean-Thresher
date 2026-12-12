import time
from pathlib import Path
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


def export_3d_presentation():
    start_time = time.time()

    repo_root = Path(__file__).resolve().parent.parent
    exports_dir = repo_root / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)

    print("Building 3D assembly for presentation export...")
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

    # Format: (geometry, part_name, (R, G, B, Alpha))
    # ExternalWalls uses Alpha = 0.25 so viewers can see the internal drum and baffles
    parts_with_colors = [
        (frame, "SquareTubeFrame", (0.27, 0.51, 0.71, 1.0)),
        (surface_top, "SurfaceTop_Punched", (0.87, 0.72, 0.53, 1.0)),
        (drum_with_passage, "ThreshingDrum_Perforated", (0.18, 0.55, 0.34, 1.0)),
        (end_covers, "DrumEndCovers_2x", (0.18, 0.31, 0.31, 1.0)),
        (shaft_seals, "RotaryShaftSeals_2x", (0.85, 0.15, 0.65, 1.0)),
        (pillow_blocks, "PillowBlockBearings_2x", (0.20, 0.80, 0.20, 1.0)),
        (spiked_shaft, "SpikedRotorShaft", (0.85, 0.65, 0.13, 1.0)),
        (pulley, "DrivenPulley_150mm", (0.86, 0.08, 0.24, 1.0)),
        (square_funnel, "FeedHopper_Top", (1.00, 0.50, 0.31, 1.0)),
        (exit_funnel, "ExitChute_WithBaffles", (1.00, 0.55, 0.00, 1.0)),
        (external_walls, "ExternalWalls_Translucent", (0.44, 0.50, 0.56, 0.25)),
        (aspirator_hood, "AspiratorHood", (0.00, 0.50, 0.50, 1.0)),
        (cyclone, "CycloneSeparator", (0.58, 0.44, 0.86, 1.0)),
        (blower, "SuctionBlower_200mm", (1.00, 0.27, 0.00, 1.0)),
        (motor_bracket, "MotorMountBracket", (0.27, 0.51, 0.71, 1.0)),
        (motor_unit, "DriveMotorAndPulley", (0.41, 0.41, 0.41, 1.0)),
        (v_belt, "VBelt_Drive", (0.12, 0.12, 0.12, 1.0)),
    ]

    assy = cq.Assembly(name="MungbeanThresher_v01")
    for geom, name, rgba in parts_with_colors:
        assy.add(geom, name=name, color=cq.Color(*rgba))

    glb_path = exports_dir / "MungbeanThresher_3D_Presentation.glb"
    print(f"Writing interactive 3D model to: {glb_path}")
    assy.save(str(glb_path))

    size_mb = glb_path.stat().st_size / (1024.0 * 1024.0)
    elapsed = time.time() - start_time
    print(f"Done in {elapsed:.1f}s! File size: {size_mb:.2f} MB")


if __name__ == "__main__":
    export_3d_presentation()