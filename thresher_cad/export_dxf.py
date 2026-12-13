"""Phase 7 DXF flat-pattern exports for laser-cut plate parts.

Writes clean 2D profiles (millimetres) for the pilot flat parts:
  dxf/EndCovers_20mm_55Bore_2x.dxf  one cover plate (qty 2), centre-origin:
                                    Ø540 outer, Ø55 bore, 8x Ø9 on PCD510
  dxf/SurfaceTop_Punched.dxf        deck plate, corner-origin (matches CAD
                                    global X/Y): 1000x750 outline, 500x500
                                    cutout, 26 flange holes + 8 funnel holes

Cover bolt-hole angles (22.5 deg offset, 45 deg pitch) mirror drum.py.
Deck hole positions come from cq_helpers (same source as the 3D builders),
so the DXF cannot drift from the modeled hole patterns.
"""

import math
from pathlib import Path

import ezdxf
from ezdxf import units

import config as cfg
from cq_helpers import rect_bolt_positions, rect_flange_bolt_positions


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
    msp.add_circle((0, 0), radius=cfg.COVER_BORE_DIA / 2.0, dxfattribs={"layer": "profile"})
    for i in range(cfg.COVER_BOLT_COUNT):
        ang = math.radians(22.5 + 360.0 * i / cfg.COVER_BOLT_COUNT)
        x = (cfg.COVER_BOLT_PCD / 2.0) * math.cos(ang)
        y = (cfg.COVER_BOLT_PCD / 2.0) * math.sin(ang)
        msp.add_circle((x, y), radius=cfg.COVER_BOLT_HOLE_DIA / 2.0,
                       dxfattribs={"layer": "profile"})
    doc.saveas(path)
    return 2 + cfg.COVER_BOLT_COUNT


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
    return cover_path, deck_path


if __name__ == "__main__":
    export_all_dxf()
