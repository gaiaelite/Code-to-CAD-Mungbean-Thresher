"""Phase 7 DXF flat-pattern exports for laser-cut plate/sheet parts.

Writes clean 2D profiles (millimetres) for the pilot flat parts:
  dxf/EndCovers_20mm_55Bore_2x.dxf  one cover plate (qty 2), centre-origin:
                                    Ø540 outer, Ø55 bore, 8x Ø9 on PCD510
  dxf/SurfaceTop_Punched.dxf        deck plate, corner-origin (matches CAD
                                    global X/Y): 1000x750 outline, 500x500
                                    cutout, 26 flange holes + 8 funnel holes
  dxf/ExternalWalls_*.dxf           wall panels (front/back, side w/ bore),
                                    flange rings, reinforcement plates
  dxf/ExitFunnel_*.dxf              frustum trapezoids, baffle, bottom flange
  dxf/WinnowingScreen_Mesh.dxf      perforated mesh infill (shared hole pattern)

Panel files are centre-origin unless noted; quantities are in the filenames'
printout / docs/bom.md. Trapezoid panels are per-panel blanks (butt-welded
corners) derived from the loft dimensions in config.py.

Cover bolt-hole angles (22.5 deg offset, 45 deg pitch) mirror drum.py.
Deck hole positions come from cq_helpers (same source as the 3D builders),
so the DXF cannot drift from the modeled hole patterns.
"""

import math
from pathlib import Path

import ezdxf
from ezdxf import units

import config as cfg
from cq_helpers import (
    exit_chute_offsets,
    rect_bolt_positions,
    rect_flange_bolt_positions,
    screen_mesh_holes,
)


def _new_doc():
    doc = ezdxf.new("R2010")
    doc.units = units.MM
    doc.header["$INSUNITS"] = units.MM
    doc.layers.add("profile")
    msp = doc.modelspace()
    return doc, msp


def export_cover_dxf(path: Path):
    doc, msp = _new_doc()
    msp.add_circle((0, 0), radius=cfg.END_RING_OD / 2.0, dxfattribs={"layer": "profile"})
    # Seal pocket bore (68) at the outer face + shaft clearance bore (55) through
    msp.add_circle((0, 0), radius=cfg.COVER_BORE_DIA / 2.0, dxfattribs={"layer": "profile"})
    msp.add_circle((0, 0), radius=cfg.COVER_THROUGH_BORE_DIA / 2.0, dxfattribs={"layer": "profile"})
    for i in range(cfg.COVER_BOLT_COUNT):
        ang = math.radians(22.5 + 360.0 * i / cfg.COVER_BOLT_COUNT)
        x = (cfg.COVER_BOLT_PCD / 2.0) * math.cos(ang)
        y = (cfg.COVER_BOLT_PCD / 2.0) * math.sin(ang)
        msp.add_circle((x, y), radius=cfg.COVER_BOLT_HOLE_DIA / 2.0,
                       dxfattribs={"layer": "profile"})
    doc.saveas(path)
    return 3 + cfg.COVER_BOLT_COUNT


def export_deck_dxf(path: Path):
    doc, msp = _new_doc()
    msp.add_lwpolyline(
        [(0, 0), (cfg.L, 0), (cfg.L, cfg.W), (0, cfg.W)],
        close=True, dxfattribs={"layer": "profile"},
    )
    cx0, cy0 = cfg.L / 2.0 - cfg.CUTOUT_SIZE / 2.0, cfg.W / 2.0 - cfg.CUTOUT_SIZE / 2.0
    msp.add_lwpolyline(
        [(cx0, cy0), (cx0 + cfg.CUTOUT_SIZE, cy0),
         (cx0 + cfg.CUTOUT_SIZE, cy0 + cfg.CUTOUT_SIZE), (cx0, cy0 + cfg.CUTOUT_SIZE)],
        close=True, dxfattribs={"layer": "profile"},
    )
    holes = rect_flange_bolt_positions() + rect_bolt_positions(
        cfg.L / 2.0, cfg.W / 2.0, 544.0, 544.0
    )
    for bx, by in holes:
        msp.add_circle((bx, by), radius=cfg.FLANGE_BOLT_HOLE_DIA / 2.0,
                       dxfattribs={"layer": "profile"})
    doc.saveas(path)
    return len(holes)


def _rect(msp, w, h):
    msp.add_lwpolyline(
        [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)],
        close=True, dxfattribs={"layer": "profile"},
    )


def _circle(msp, x, y, r):
    msp.add_circle((x, y), radius=r, dxfattribs={"layer": "profile"})


def _trapezoid(msp, bot_w, top_w, slant_h):
    msp.add_lwpolyline(
        [(-bot_w / 2, 0), (bot_w / 2, 0), (top_w / 2, slant_h), (-top_w / 2, slant_h)],
        close=True, dxfattribs={"layer": "profile"},
    )


def export_walls_frontback_dxf(path):
    # Front/back wall panel: corner-post notches leave X 10..990, top-bar
    # notch leaves Z 1000..1490 (centred profile, qty 2)
    doc, msp = _new_doc()
    h = (cfg.H - cfg.T) - (cfg.CYL_CENTER_Z - cfg.CYL_DIA / 2.0)
    _rect(msp, cfg.L - 20.0, h)
    doc.saveas(path)
    return 0


def export_walls_side_dxf(path):
    # Side wall panel (qty 2, mirrored): Y 10..740 x Z 1000..1490, Ø55 shaft
    # bore + 4x Ø16 UCF bolt holes centred on the shaft (centred profile)
    doc, msp = _new_doc()
    h = (cfg.H - cfg.T) - (cfg.CYL_CENTER_Z - cfg.CYL_DIA / 2.0)
    _rect(msp, cfg.W - 20.0, h)
    _circle(msp, 0, 0, cfg.WALL_SHAFT_BORE_DIA / 2.0)
    half = cfg.UCF_BOLT_SPACING / 2.0
    for dy in (-half, half):
        for dz in (-half, half):
            _circle(msp, dy, dz, cfg.UCF_BOLT_HOLE_DIA / 2.0)
    doc.saveas(path)
    return 5


def export_flange_ring_dxf(path):
    # 1000x750 flange ring (floor: walls bottom/top + exit top, qty 3):
    # outer 1000x750, inner 940x690, 26x Ø6.5 holes (centred profile)
    doc, msp = _new_doc()
    _rect(msp, cfg.L, cfg.W)
    _rect(msp, cfg.L - 2 * cfg.SHEET_FLANGE_WIDTH, cfg.W - 2 * cfg.SHEET_FLANGE_WIDTH)
    holes = rect_flange_bolt_positions()
    for bx, by in holes:
        _circle(msp, bx - cfg.L / 2.0, by - cfg.W / 2.0, cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
    doc.saveas(path)
    return len(holes)


def export_reinforcement_plate_dxf(path):
    # Bearing reinforcement plate 200x200 (qty 2): Ø55 bore + 4x Ø16 holes
    doc, msp = _new_doc()
    _rect(msp, cfg.BEARING_PLATE_SIZE, cfg.BEARING_PLATE_SIZE)
    _circle(msp, 0, 0, cfg.WALL_SHAFT_BORE_DIA / 2.0)
    half = cfg.UCF_BOLT_SPACING / 2.0
    for dy in (-half, half):
        for dz in (-half, half):
            _circle(msp, dy, dz, cfg.UCF_BOLT_HOLE_DIA / 2.0)
    doc.saveas(path)
    return 5


def export_exit_panels_dxf(frontback_path, side_path):
    doc, msp = _new_doc()
    slant_fb = math.hypot(cfg.EXIT_CHUTE_H, (cfg.EXIT_CHUTE_TOP_OUT_Y - cfg.EXIT_CHUTE_BOT_Y) / 2.0)
    _trapezoid(msp, cfg.EXIT_CHUTE_BOT_Y, cfg.EXIT_CHUTE_TOP_OUT_Y, slant_fb)
    doc.saveas(frontback_path)
    doc, msp = _new_doc()
    slant_side = math.hypot(cfg.EXIT_CHUTE_H, (cfg.EXIT_CHUTE_TOP_OUT_X - cfg.EXIT_CHUTE_BOT_X) / 2.0)
    _trapezoid(msp, cfg.EXIT_CHUTE_BOT_X, cfg.EXIT_CHUTE_TOP_OUT_X, slant_side)
    doc.saveas(side_path)


def export_exit_bottom_flange_dxf(path):
    # Exit bottom flange ring matching hood top flange: outer 546x246,
    # inner 496x196, 8x Ø6.5 on 523x223 pattern (centred profile)
    doc, msp = _new_doc()
    outer_w = cfg.ASPIRATOR_X + 2 * cfg.ASPIRATOR_THICK + 40.0
    outer_h = cfg.ASPIRATOR_Y + 2 * cfg.ASPIRATOR_THICK + 40.0
    _rect(msp, outer_w, outer_h)
    _rect(msp, cfg.EXIT_CHUTE_BOT_X - 4.0, cfg.EXIT_CHUTE_BOT_Y - 4.0)
    holes = rect_bolt_positions(0, 0, 523.0, 223.0)
    for bx, by in holes:
        _circle(msp, bx, by, cfg.FLANGE_BOLT_HOLE_DIA / 2.0)
    doc.saveas(path)
    return len(holes)


def export_baffle_dxf(path):
    # Internal baffle plate (qty 2, mirrored): trapezoid from bottom inner
    # width to top inner width (shared offset solver), slant along the plate
    _, _, _, top_in_y = exit_chute_offsets()
    doc, msp = _new_doc()
    slant = math.hypot(
        cfg.EXIT_CHUTE_H, cfg.BAFFLE_LEFT_BOT_X - cfg.BAFFLE_LEFT_TOP_X
    )
    _trapezoid(msp, cfg.EXIT_CHUTE_BOT_Y, top_in_y, slant)
    doc.saveas(path)


def export_screen_mesh_dxf(path):
    # Perforated mesh infill (centred): panel minus frame bars, shared hole pattern
    doc, msp = _new_doc()
    mesh_w = cfg.SCREEN_PANEL_W - 2 * cfg.SCREEN_FRAME_W
    mesh_l = cfg.SCREEN_SLOPE_LEN - 2 * cfg.SCREEN_FRAME_W
    _rect(msp, mesh_w, mesh_l)
    holes = screen_mesh_holes()
    for bx, by in holes:
        _circle(msp, bx, by, cfg.SCREEN_HOLE_DIA / 2.0)
    doc.saveas(path)
    return len(holes)


def export_drum_shell_dxf(path):
    # Developed drum shell blank: circumference x axial length (u=0 at the
    # bottom of the drum, u=pi*R at the top). Ø6 holes, 10 mm staggered pitch,
    # skipped where the square top chute opens through the shell
    # (axial 125..625 mm and within 80 deg of the top).
    doc, msp = _new_doc()
    r = cfg.CYL_DIA / 2.0
    circ = math.pi * cfg.CYL_DIA
    _rect(msp, circ, cfg.CYL_LEN)
    # _rect centres at origin; shift pattern logic below is centre-based.
    pitch = cfg.DRUM_PERF_FAB_PITCH
    hole_r = cfg.DRUM_PERF_FAB_DIA / 2.0
    u_top = math.pi * r
    skip_half_width = math.radians(80.0) * r
    count = 0
    row = 0
    v = -cfg.CYL_LEN / 2.0 + pitch / 2.0
    while v < cfg.CYL_LEN / 2.0:
        u_offset = (pitch / 2.0) if row % 2 else 0.0
        u = -circ / 2.0 + pitch / 2.0 + u_offset
        while u < circ / 2.0 - pitch / 4.0:
            # u in [0, circ) from bottom, for the chute-skip test
            u_from_bottom = u + circ / 2.0
            axial_from_start = v + cfg.CYL_LEN / 2.0
            in_chute_axial = 125.0 <= axial_from_start <= 625.0
            near_top = abs(u_from_bottom - u_top) <= skip_half_width
            if not (in_chute_axial and near_top):
                _circle(msp, u, v, hole_r)
                count += 1
            u += pitch
        v += pitch
        row += 1
    doc.saveas(path)
    return count


def export_end_ring_dxf(path):
    # Drum end-ring flange (qty 2): Ø540/Ø480 ring, 8x Ø9 on PCD510
    doc, msp = _new_doc()
    _circle(msp, 0, 0, cfg.END_RING_OD / 2.0)
    _circle(msp, 0, 0, cfg.END_RING_ID / 2.0)
    for i in range(cfg.COVER_BOLT_COUNT):
        ang = math.radians(22.5 + 360.0 * i / cfg.COVER_BOLT_COUNT)
        _circle(
            msp,
            (cfg.COVER_BOLT_PCD / 2.0) * math.cos(ang),
            (cfg.COVER_BOLT_PCD / 2.0) * math.sin(ang),
            cfg.COVER_BOLT_HOLE_DIA / 2.0,
        )
    doc.saveas(path)
    return 2 + cfg.COVER_BOLT_COUNT


def export_chute_panels_dxf(side_path, end_path):
    # Square top-chute panels (qty 2 each): side panels are flat rectangles;
    # end panels have an arched bottom edge following the drum shell (R250)
    chute_h = cfg.TOP_SURFACE_Z - cfg.CYL_CENTER_Z
    doc, msp = _new_doc()
    msp.add_lwpolyline(
        [(0, 0), (cfg.CHUTE_W, 0), (cfg.CHUTE_W, chute_h), (0, chute_h)],
        close=True, dxfattribs={"layer": "profile"},
    )
    doc.saveas(side_path)

    doc, msp = _new_doc()
    pts = []
    for i in range(21):
        x = cfg.CHUTE_W * i / 20.0
        z = math.sqrt(max(0.0, (cfg.CYL_DIA / 2.0) ** 2 - (x - cfg.CHUTE_W / 2.0) ** 2))
        pts.append((x, z))
    pts += [(cfg.CHUTE_W, chute_h), (0, chute_h)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "profile"})
    doc.saveas(end_path)


def export_all_dxf():
    repo_root = Path(__file__).resolve().parent.parent
    dxf_dir = repo_root / "dxf"
    dxf_dir.mkdir(parents=True, exist_ok=True)

    cover_path = dxf_dir / "EndCovers_20mm_55Bore_2x.dxf"
    n = export_cover_dxf(cover_path)
    print(f"[OK] {cover_path} ({n} circles: outer + bore + {n - 2} bolt holes, qty 2)")

    deck_path = dxf_dir / "SurfaceTop_Punched.dxf"
    n = export_deck_dxf(deck_path)
    print(f"[OK] {deck_path} (outline + cutout + {n} holes)")

    panel_exports = [
        ("ExternalWalls_FrontBackPanel.dxf", export_walls_frontback_dxf, "980x490 rect, qty 2"),
        ("ExternalWalls_SidePanel.dxf", export_walls_side_dxf, "730x490 + bore + 4x Ø16, qty 2"),
        ("FlangeRing_1000x750.dxf", export_flange_ring_dxf, "940x690 ring + 26 holes, qty 3"),
        ("BearingReinforcementPlate.dxf", export_reinforcement_plate_dxf, "200x200 + bore + 4x Ø16, qty 2"),
        ("ExitFunnel_BottomFlange.dxf", export_exit_bottom_flange_dxf, "496x196 ring + 8 holes, qty 1"),
        ("ExitFunnel_Baffle.dxf", export_baffle_dxf, "trapezoid baffle, qty 2"),
        ("WinnowingScreen_Mesh.dxf", export_screen_mesh_dxf, "perforated mesh infill, qty 1"),
    ]
    paths = [cover_path, deck_path]
    for filename, fn, note in panel_exports:
        p = dxf_dir / filename
        extra = fn(p)
        detail = f" + {extra} holes" if extra else ""
        print(f"[OK] {p} ({note}{detail})")
        paths.append(p)

    drum_path = dxf_dir / "DrumShell_Perforated.dxf"
    n = export_drum_shell_dxf(drum_path)
    print(f"[OK] {drum_path} (developed 1571x750 blank + {n} x Ø6 holes, qty 1, roll to Ø500)")
    paths.append(drum_path)

    ring_path = dxf_dir / "DrumEndRing_540x480.dxf"
    n = export_end_ring_dxf(ring_path)
    print(f"[OK] {ring_path} (Ø540/480 ring + 8 holes, qty 2)")
    paths.append(ring_path)

    chute_side = dxf_dir / "DrumChute_SidePanel.dxf"
    chute_end = dxf_dir / "DrumChute_EndPanel.dxf"
    export_chute_panels_dxf(chute_side, chute_end)
    print(f"[OK] {chute_side} (500x270 rect, qty 2)")
    print(f"[OK] {chute_end} (arched-bottom panel, qty 2)")
    paths += [chute_side, chute_end]

    fb_path = dxf_dir / "ExitFunnel_FrontBackPanel.dxf"
    side_path = dxf_dir / "ExitFunnel_SidePanel.dxf"
    export_exit_panels_dxf(fb_path, side_path)
    print(f"[OK] {fb_path} (trapezoid 200->750, qty 2)")
    print(f"[OK] {side_path} (trapezoid 500->1000, qty 2)")
    paths += [fb_path, side_path]
    return paths


if __name__ == "__main__":
    export_all_dxf()
