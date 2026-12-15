"""Render the 4-view SVG sheet.

Premium (default): projections of the full assembly with overall labels only,
written to exports/views/ + exports/MungbeanThresher_4View_Presentation.svg.

Budget: `--profile budget --dims` renders the budget assembly (same scope as
the budget BOM/STEP) with dimension lines on the front, top and side views, and
writes to exports/budget/ so the premium export is untouched.

Usage (repo root):
  .\\.venv\\Scripts\\python.exe thresher_cad\\render_views.py
  .\\.venv\\Scripts\\python.exe thresher_cad\\render_views.py --profile budget --dims
"""

import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import cadquery as cq

import config as cfg
from assembly import build_parts

NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
TRANSFORM = re.compile(
    r"scale\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)\s*translate\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)"
)
COLOR = "#0f172a"


# ---------------------------------------------------------------- dimensions
def _transform(svg_text):
    m = TRANSFORM.search(svg_text)
    return tuple(float(g) for g in m.groups()) if m else None


def _path_extents(svg_text):
    xs, ys = [], []
    for d in re.findall(r'\sd="([^"]+)"', svg_text):
        vals = [float(v) for v in NUM.findall(d)]
        xs.extend(vals[0::2])
        ys.extend(vals[1::2])
    return (min(xs), max(xs), min(ys), max(ys)) if xs else None


def _calibrate(lo, hi, bb):
    """Best (axis, sign) whose model bbox range matches the projected [lo, hi]."""
    best = None
    for axis in ("x", "y", "z"):
        v0, v1 = getattr(bb, f"{axis}min"), getattr(bb, f"{axis}max")
        for sign in (1, -1):
            a, b = sorted((sign * v0, sign * v1))
            err = abs(a - lo) + abs(b - hi)
            if best is None or err < best[2]:
                best = (axis.upper(), sign, err)
    return best


def _view_map(svg_text, bb):
    """(to_svg, svg_extents, calibration) for one projected view."""
    sx, sy, tx, ty = _transform(svg_text)
    x0, x1, y0, y1 = _path_extents(svg_text)
    h_axis, h_sign, h_err = _calibrate(x0, x1, bb)
    v_axis, v_sign, v_err = _calibrate(y0, y1, bb)

    def to_svg(point):
        coords = {"X": point[0], "Y": point[1], "Z": point[2]}
        return sx * (h_sign * coords[h_axis] + tx), sy * (v_sign * coords[v_axis] + ty)

    xs = sorted((sx * (x0 + tx), sx * (x1 + tx)))
    ys = sorted((sy * (y0 + ty), sy * (y1 + ty)))
    return to_svg, (xs[0], xs[1], ys[0], ys[1]), (h_axis, h_err, v_axis, v_err)


def _dim(marker, side, p0, p1, offset, text, to_svg, ext):
    """One dimension line between 3D points p0/p1, offset outside the drawing."""
    ax, ay = to_svg(p0)
    bx, by = to_svg(p1)
    x0, x1, y0, y1 = ext
    out = []
    if side in ("below", "above"):
        a, b = sorted((ax, bx))
        y = (y1 + offset) if side == "below" else (y0 - offset)
        edge = y1 if side == "below" else y0
        tick = 5.0 if side == "below" else -5.0
        for x in (a, b):
            out.append(f'<line x1="{x:.1f}" y1="{edge:.1f}" x2="{x:.1f}" y2="{y + tick:.1f}" stroke="{COLOR}" stroke-width="0.35"/>')
        out.append(f'<line x1="{a:.1f}" y1="{y:.1f}" x2="{b:.1f}" y2="{y:.1f}" stroke="{COLOR}" stroke-width="0.5" marker-start="url(#{marker})" marker-end="url(#{marker})"/>')
        ty = y - 2.0 if side == "below" else y + 7.0
        out.append(f'<text x="{(a + b) / 2:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="7" fill="{COLOR}">{text}</text>')
    else:
        a, b = sorted((ay, by))
        x = (x1 + offset) if side == "right" else (x0 - offset)
        edge = x1 if side == "right" else x0
        tick = 5.0 if side == "right" else -5.0
        for y in (a, b):
            out.append(f'<line x1="{edge:.1f}" y1="{y:.1f}" x2="{x + tick:.1f}" y2="{y:.1f}" stroke="{COLOR}" stroke-width="0.35"/>')
        out.append(f'<line x1="{x:.1f}" y1="{a:.1f}" x2="{x:.1f}" y2="{b:.1f}" stroke="{COLOR}" stroke-width="0.5" marker-start="url(#{marker})" marker-end="url(#{marker})"/>')
        tx = x + 8.0 if side == "right" else x - 2.5
        out.append(f'<text transform="translate({tx:.1f},{(a + b) / 2:.1f}) rotate(-90)" text-anchor="middle" font-family="Arial, sans-serif" font-size="7" fill="{COLOR}">{text}</text>')
    return out


def _dimensions(view_id, bb, to_svg, ext, marker, h_axis, v_axis):
    out = []

    def point(axis, value):
        coords = {"X": 0.0, "Y": 0.0, "Z": 0.0}
        coords[axis] = value
        return (coords["X"], coords["Y"], coords["Z"])

    def span(axis):
        return getattr(bb, axis.lower() + "min"), getattr(bb, axis.lower() + "max")

    def add(side, p0, p1, offset, text):
        out.extend(_dim(marker, side, p0, p1, offset, text, to_svg, ext))

    h0, h1 = span(h_axis)
    v0, v1 = span(v_axis)

    if view_id == "front":
        add("below", point(h_axis, h0), point(h_axis, h1), 16, f"{h1 - h0:.0f}")
        add("right", point(v_axis, v0), point(v_axis, v1), 16, f"{v1 - v0:.0f}")
        add("below", point(h_axis, cfg.CYL_CENTER_Z - cfg.CYL_DIA / 2),
            point(h_axis, cfg.CYL_CENTER_Z + cfg.CYL_DIA / 2), 32,
            f"Ø{cfg.CYL_DIA:.0f} c/l {cfg.CYL_CENTER_Z:.0f}")
        add("below", point(h_axis, 0), point(h_axis, cfg.TOP_SURFACE_Z), 48, f"deck {cfg.TOP_SURFACE_Z:.0f}")
    elif view_id == "top":
        add("below", point(h_axis, h0), point(h_axis, h1), 16, f"{h1 - h0:.0f}")
        add("right", point(v_axis, v0), point(v_axis, v1), 16, f"{v1 - v0:.0f}")
        add("right", point(v_axis, 0), point(v_axis, cfg.W / 2), 34, f"axis {cfg.W / 2:.0f}")
        add("below", point(h_axis, cfg.L / 2 - cfg.CUTOUT_SIZE / 2),
            point(h_axis, cfg.L / 2 + cfg.CUTOUT_SIZE / 2), 32, f"cutout {cfg.CUTOUT_SIZE:.0f}")
        add("below", point(h_axis, cfg.L / 2 - cfg.FUNNEL_TOP_W / 2),
            point(h_axis, cfg.L / 2 + cfg.FUNNEL_TOP_W / 2), 48, f"hopper {cfg.FUNNEL_TOP_W:.0f}")
    elif view_id == "side":
        add("below", point(h_axis, h0), point(h_axis, h1), 16, f"{h1 - h0:.0f}")
        add("right", point(v_axis, v0), point(v_axis, v1), 16, f"{v1 - v0:.0f}")
        add("right", point(h_axis, 0), point(h_axis, cfg.CYL_CENTER_Z), 34, f"c/l {cfg.CYL_CENTER_Z:.0f}")
        z_hood0 = cfg.CYL_CENTER_Z - cfg.CYL_DIA / 2 - cfg.EXIT_CHUTE_H - cfg.ASPIRATOR_H
        z_hood1 = cfg.CYL_CENTER_Z - cfg.CYL_DIA / 2 - cfg.EXIT_CHUTE_H
        add("right", point(h_axis, z_hood0), point(h_axis, z_hood1), 52,
            f"hood {z_hood0:.0f}-{z_hood1:.0f}")
    return out


def _annotate(view_id, raw_svg, bb):
    """Return dimension SVG elements for one view (empty if it can't calibrate)."""
    if _transform(raw_svg) is None or _path_extents(raw_svg) is None:
        return ""
    to_svg, ext, calib = _view_map(raw_svg, bb)
    marker = f"arrow-{view_id}"
    print(f"    {view_id}: horizontal axis {calib[0]} (err {calib[1]:.1f} mm), "
          f"vertical axis {calib[2]} (err {calib[3]:.1f} mm)")
    defs = (f'<defs><marker id="{marker}" markerWidth="6" markerHeight="6" refX="3" refY="3" '
            f'orient="auto-start-reverse"><path d="M6,0 L0,3 L6,6 z" fill="{COLOR}"/></marker></defs>')
    return defs + "".join(_dimensions(view_id, bb, to_svg, ext, marker, calib[0], calib[2]))


# ---------------------------------------------------------------- sheet
def generate_presentation_sheet(profile="premium", dims=False):
    repo_root = Path(__file__).resolve().parent.parent
    if profile == "budget":
        from budget_profile import BUDGET_EXCLUDE_PARTS, assembly_overrides
        from main_assembly import build_entries

        shapes = [e[0] for e in build_entries(exclude=BUDGET_EXCLUDE_PARTS, overrides=assembly_overrides())]
        exports_dir = repo_root / "exports" / "budget"
        views_dir = exports_dir / "views"
        sheet_path = exports_dir / "MungbeanThresher_Budget_4View_Dimensioned.svg"
        title = "MUNGBEAN THRESHER - BUDGET PROTOTYPE (PHP 40k) - DIMENSIONED VIEWS"
        side_title = "RIGHT SIDE VIEW (DRIVE)"
    else:
        shapes = list(build_parts().values())
        exports_dir = repo_root / "exports"
        views_dir = exports_dir / "views"
        sheet_path = exports_dir / "MungbeanThresher_4View_Presentation.svg"
        title = "MUNGBEAN THRESHER & PNEUMATIC SEPARATOR - INITIAL PROTOTYPE (v0.1)"
        side_title = "RIGHT SIDE VIEW (DRIVE & CYCLONE)"
    views_dir.mkdir(parents=True, exist_ok=True)

    print(f"Building assembly for 2D/3D technical views ({profile})...")
    full_machine = cq.Compound.makeCompound(shapes)
    bb = full_machine.BoundingBox()

    views = [
        {"id": "iso", "title": "3D ISOMETRIC PERSPECTIVE",
         "dim_label": f"Overall Envelope: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm",
         "dir": (1.0, -1.1, 0.75), "pos": (40, 80)},
        {"id": "front", "title": "FRONT VIEW (OPERATOR SIDE)",
         "dim_label": f"Width (X): {bb.xlen:.0f} mm  |  Height (Z): {bb.zlen:.0f} mm",
         "dir": (0.0, -1.0, 0.0), "pos": (540, 80)},
        {"id": "top", "title": "TOP PLAN VIEW",
         "dim_label": f"Width (X): {bb.xlen:.0f} mm  |  Depth (Y): {bb.ylen:.0f} mm",
         "dir": (0.0, 0.0, 1.0), "pos": (40, 460)},
        {"id": "side", "title": side_title,
         "dim_label": f"Depth (Y): {bb.ylen:.0f} mm  |  Height (Z): {bb.zlen:.0f} mm",
         "dir": (1.0, 0.0, 0.0), "pos": (540, 460)},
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
        if dims and v["id"] != "iso":
            inner_elements += _annotate(v["id"], raw_svg, bb)
            svg_file.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{panel_w - 40}" height="{panel_h - 70}">'
                f"{inner_elements}</svg>",
                encoding="utf-8",
            )
        svg_panels.append((v, inner_elements))

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="840" viewBox="0 0 1040 840">',
        '  <rect width="1040" height="840" fill="#ffffff"/>',
        '  <rect x="20" y="20" width="1000" height="800" fill="none" stroke="#1e293b" stroke-width="2"/>',
        f'  <text x="40" y="52" font-family="Arial, sans-serif" font-size="20" font-weight="bold" fill="#0f172a">{title}</text>',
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
    parser = argparse.ArgumentParser(description="Render the 4-view SVG sheet.")
    parser.add_argument("--profile", choices=["premium", "budget"], default="premium")
    parser.add_argument("--dims", action="store_true", help="add dimensions to front/top/side views")
    args = parser.parse_args()
    generate_presentation_sheet(profile=args.profile, dims=args.dims)
