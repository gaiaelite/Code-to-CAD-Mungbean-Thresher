import xml.etree.ElementTree as ET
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


def generate_presentation_sheet():
    repo_root = Path(__file__).resolve().parent.parent
    exports_dir = repo_root / "exports"
    views_dir = exports_dir / "views"
    views_dir.mkdir(parents=True, exist_ok=True)

    print("Building assembly for 2D/3D technical views...")
    drum_with_passage, end_covers, shaft_seals = build_drum_assembly()
    spiked_shaft, pulley = build_shaft_assembly()
    cyclone, blower = build_cyclone_blower()
    motor_bracket, motor_unit, v_belt = build_motor_mount()

    shapes = [
        _to_shape(build_frame()),
        _to_shape(build_surface_top()),
        _to_shape(drum_with_passage),
        _to_shape(end_covers),
        _to_shape(shaft_seals),
        _to_shape(build_bearings()),
        _to_shape(spiked_shaft),
        _to_shape(pulley),
        _to_shape(build_funnel()),
        _to_shape(build_exit_funnel()),
        _to_shape(build_external_walls()),
        _to_shape(build_aspirator_hood()),
        _to_shape(cyclone),
        _to_shape(blower),
        _to_shape(motor_bracket),
        _to_shape(motor_unit),
        _to_shape(v_belt),
    ]

    full_machine = cq.Compound.makeCompound(shapes)
    bb = full_machine.BoundingBox()

    views = [
        {
            "id": "iso",
            "title": "3D ISOMETRIC PERSPECTIVE",
            "dim_label": f"Overall Envelope: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm",
            "dir": (1.0, -1.1, 0.75),
            "pos": (40, 80),
        },
        {
            "id": "front",
            "title": "FRONT VIEW (OPERATOR SIDE)",
            "dim_label": f"Width (X): {bb.xlen:.0f} mm  |  Height (Z): {bb.zlen:.0f} mm",
            "dir": (0.0, -1.0, 0.0),
            "pos": (540, 80),
        },
        {
            "id": "top",
            "title": "TOP PLAN VIEW",
            "dim_label": f"Width (X): {bb.xlen:.0f} mm  |  Depth (Y): {bb.ylen:.0f} mm",
            "dir": (0.0, 0.0, 1.0),
            "pos": (40, 460),
        },
        {
            "id": "side",
            "title": "RIGHT SIDE VIEW (DRIVE & CYCLONE)",
            "dim_label": f"Depth (Y): {bb.ylen:.0f} mm  |  Height (Z): {bb.zlen:.0f} mm",
            "dir": (1.0, 0.0, 0.0),
            "pos": (540, 460),
        },
    ]

    panel_w, panel_h = 460, 340
    svg_panels = []

    for v in views:
        svg_file = views_dir / f"{v['id']}.svg"
        print(f"Rendering {v['title']}...")
        cq.exporters.export(
            full_machine,
            str(svg_file),
            exportType="SVG",
            opt={
                "width": panel_w - 40,
                "height": panel_h - 70,
                "marginLeft": 20,
                "marginTop": 15,
                "showAxes": False,
                "projectionDir": v["dir"],
                "strokeWidth": 0.45,
                "showHidden": False,
            },
        )
        raw_svg = svg_file.read_text(encoding="utf-8")
        root = ET.fromstring(raw_svg)
        inner_elements = "".join(ET.tostring(child, encoding="unicode") for child in root)
        svg_panels.append((v, inner_elements))

    # Build combined 1040 x 840 presentation sheet
    sheet_path = exports_dir / "MungbeanThresher_4View_Presentation.svg"
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="840" viewBox="0 0 1040 840">',
        '  <rect width="1040" height="840" fill="#ffffff"/>',
        '  <rect x="20" y="20" width="1000" height="800" fill="none" stroke="#1e293b" stroke-width="2"/>',
        '  <text x="40" y="52" font-family="Arial, sans-serif" font-size="20" font-weight="bold" fill="#0f172a">MUNGBEAN THRESHER &amp; PNEUMATIC SEPARATOR - INITIAL PROTOTYPE (v0.1)</text>',
        '  <text x="1000" y="52" text-anchor="end" font-family="Arial, sans-serif" font-size="13" fill="#475569">Units: mm | Scale: NTS</text>',
        '  <line x1="20" y1="65" x2="1020" y2="65" stroke="#1e293b" stroke-width="1.5"/>',
    ]

    for v, inner in svg_panels:
        px, py = v["pos"]
        lines.extend([
            f'  <rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>',
            f'  <text x="{px + 12}" y="{py + 22}" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#0f172a">{v["title"]}</text>',
            f'  <svg x="{px + 20}" y="{py + 30}" width="{panel_w - 40}" height="{panel_h - 65}" viewBox="0 0 {panel_w - 40} {panel_h - 70}">',
            f'    {inner}',
            '  </svg>',
            f'  <rect x="{px + 12}" y="{py + panel_h - 32}" width="{panel_w - 24}" height="22" rx="3" fill="#e2e8f0"/>',
            f'  <text x="{px + panel_w // 2}" y="{py + panel_h - 17}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#1e293b">{v["dim_label"]}</text>',
        ])

    lines.append("</svg>")
    sheet_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSaved presentation sheet to: {sheet_path}")


if __name__ == "__main__":
    generate_presentation_sheet()