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


def _to_shape(obj) -> cq.Shape:
    return obj.val() if isinstance(obj, cq.Workplane) else obj


def export_all_step():
    start_time = time.time()

    repo_root = Path(__file__).resolve().parent.parent
    parts_dir = repo_root / "parts"
    exports_dir = repo_root / "exports"
    parts_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    print("Building 3D CAD sub-assemblies...")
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
    assembly_parts = [
        (frame, "SquareTubeFrame_WithBrackets", (0.27, 0.51, 0.71, 1.0)),
        (surface_top, "SurfaceTop_Punched", (0.87, 0.72, 0.53, 1.0)),
        (drum_with_passage, "DrumWithSquarePassage", (0.18, 0.55, 0.34, 1.0)),
        (end_covers, "EndCovers_30mm_55Bore_2x", (0.18, 0.31, 0.31, 1.0)),
        (shaft_seals, "RotaryShaftSeals_PTFE_55OD_50ID_2x", (0.85, 0.15, 0.65, 1.0)),
        (pillow_blocks, "PillowBlockBearings_2x", (0.20, 0.80, 0.20, 1.0)),
        (spiked_shaft, "SpikedShaft_50mm_1250Long", (0.85, 0.65, 0.13, 1.0)),
        (pulley, "Pulley_150mmOD_Outside", (0.86, 0.08, 0.24, 1.0)),
        (square_funnel, "SquareFunnel_500to700", (1.00, 0.50, 0.31, 1.0)),
        (exit_funnel, "ExitFunnel_1000x750_to_500x200", (1.00, 0.55, 0.00, 1.0)),
        (external_walls, "ExternalWalls_10mm", (0.44, 0.50, 0.56, 1.0)),
        (aspirator_hood, "AspiratorHood_Z450_to_600", (0.00, 0.50, 0.50, 1.0)),
        (cyclone, "CycloneSeparator_200mm", (0.58, 0.44, 0.86, 1.0)),
        (blower, "SuctionBlower_200mm", (1.00, 0.27, 0.00, 1.0)),
        (motor_bracket, "MotorMountBracket", (0.27, 0.51, 0.71, 1.0)),
        (motor_unit, "MotorAndDrivePulley_75mm", (0.41, 0.41, 0.41, 1.0)),
        (v_belt, "VBelt_Drive", (0.12, 0.12, 0.12, 1.0)),
    ]

    assy = cq.Assembly(name="MungbeanThresher_FullAssembly")

    print(f"\nExporting {len(assembly_parts)} individual STEP files to: {parts_dir}")
    for obj, name, rgba in assembly_parts:
        shape = _to_shape(obj)
        out_path = parts_dir / f"{name}.step"
        cq.exporters.export(shape, str(out_path), exportType="STEP")
        assy.add(obj, name=name, color=cq.Color(*rgba))
        print(f"  [OK] {out_path.name}")

    full_assembly_path = exports_dir / "MungbeanThresher_FullAssembly.step"
    print(f"\nExporting colored assembly STEP to: {full_assembly_path}")
    assy.save(str(full_assembly_path))

    elapsed = time.time() - start_time
    print(f"Done in {elapsed:.1f}s!")


if __name__ == "__main__":
    export_all_step()