"""Pedal / bicycle-sprocket drive variant (Phase 7, interface per spec Q8/Q9).

Interchangeable with the motor variant: the cog + adapter hub mount on the
drum shaft stub in the common drive bay (right side, belt/chain plane
X ~1086), and a bicycle crankset (44T chainring, 170 mm arms, bottom-bracket
axle on a floor stand) drives it by chain. Not part of the main assembly -
build/verify standalone (tests/check_variants.py) or swap in place of the
motor mount + driven pulley.
"""

import math

import cadquery as cq
import config as cfg
from motor_mount import _belt_loop


def _annulus_x(x_start, length, r_out, r_in, cy, cz):
    return (
        cq.Workplane("YZ")
        .circle(r_out)
        .circle(r_in)
        .extrude(length)
        .translate((x_start, cy, cz))
    )


def _cylinder_x(x_start, length, radius, cy, cz):
    return (
        cq.Workplane("YZ")
        .circle(radius)
        .extrude(length)
        .translate((x_start, cy, cz))
    )


def build_pedal_drive():
    shaft_cy, shaft_cz = cfg.W / 2.0, cfg.CYL_CENTER_Z
    crank_cy, crank_cz = cfg.PEDAL_CRANK_Y, cfg.PEDAL_CRANK_Z
    chain_plane_x = 1086.0  # centre of the cog/chainring plane (pulley plane +14)

    # Drum-shaft cog + adapter hub (replaces the driven pulley in this variant)
    hub = _annulus_x(1060.0, 30.0, 35.0, cfg.SHAFT_R, shaft_cy, shaft_cz)
    cog = _annulus_x(
        chain_plane_x - 4.0, 8.0, cfg.PEDAL_COG_OD / 2.0, 15.0, shaft_cy, shaft_cz
    )
    drum_sprocket = hub.union(cog)

    # Chainring (local build at origin, then placed at the crank centre)
    ring_r = cfg.PEDAL_CHAIN_RING_OD / 2.0
    chainring = _annulus_x(-2.0, 4.0, ring_r, ring_r - 15.0, 0.0, 0.0)
    chainring = chainring.union(_annulus_x(-10.0, 20.0, 18.0, 12.0, 0.0, 0.0))
    for k in range(5):
        arm = (
            cq.Workplane("XY")
            .box(4.0, ring_r - 15.0 - 18.0, 18.0)
            .translate((0, (18.0 + ring_r - 15.0) / 2.0, 0))
            .rotate((0, 0, 0), (1, 0, 0), 72.0 * k)
        )
        chainring = chainring.union(arm)
    chainring = chainring.translate((chain_plane_x, crank_cy, crank_cz))

    # Crank axle + arms + pedal spindles/platforms (one rotating assembly)
    axle = _cylinder_x(chain_plane_x - 90.0, 180.0, 12.0, crank_cy, crank_cz)
    crankset = chainring.union(axle)
    for arm_x, arm_angle, spindle_dir in ((1175.0, -60.0, 1), (1009.0, 120.0, -1)):
        arm = (
            cq.Workplane("XY")
            .box(14.0, cfg.PEDAL_CRANK_ARM, 24.0)
            .translate((0, cfg.PEDAL_CRANK_ARM / 2.0, 0))
            .rotate((0, 0, 0), (1, 0, 0), arm_angle)
            .translate((arm_x, crank_cy, crank_cz))
        )
        crankset = crankset.union(arm)
        end_y = crank_cy + cfg.PEDAL_CRANK_ARM * math.cos(math.radians(arm_angle))
        end_z = crank_cz + cfg.PEDAL_CRANK_ARM * math.sin(math.radians(arm_angle))
        if spindle_dir > 0:
            spindle_x0 = arm_x + 7.0
            platform_cx = arm_x + 7.0 + 44.0
        else:
            spindle_x0 = arm_x - 7.0 - 44.0
            platform_cx = arm_x - 7.0 - 44.0
        spindle = _cylinder_x(spindle_x0, 44.0, 6.0, end_y, end_z)
        platform = cq.Workplane("XY").box(100.0, 70.0, 12.0).translate(
            (platform_cx, end_y, end_z)
        )
        crankset = crankset.union(spindle).union(platform)

    # Floor stand: two bearing plates + feet, bolted to the floor
    stand = None
    for plate_x in (1040.0, 1162.0):
        plate = cq.Workplane("XY").box(6.0, 340.0, cfg.PEDAL_CRANK_Z).translate(
            (plate_x, crank_cy, cfg.PEDAL_CRANK_Z / 2.0)
        )
        plate = plate.cut(_cylinder_x(plate_x - 5.0, 16.0, 35.0, crank_cy, crank_cz))
        # Arch notch over the frame motor tie bar (raised to Z=300 for carriage
        # wheel clearance; Y560-610, Z275-325 in machine coords)
        plate = plate.cut(
            cq.Workplane("XY").box(10.0, 60.0, 56.0).translate((plate_x, 585.0, 300.0))
        )
        housing = _annulus_x(plate_x - 6.0, 12.0, 35.0, 12.0, crank_cy, crank_cz)
        # Two foot pads straddling the tie bar (front pad Y470-560, back Y610-830)
        foot = None
        for pad_cy, pad_len, hole_ys in (
            (515.0, 90.0, (500.0,)),
            (720.0, 220.0, (700.0, 800.0)),
        ):
            pad = cq.Workplane("XY").box(70.0, pad_len, 6.0).translate((plate_x, pad_cy, 3.0))
            for fy in hole_ys:
                foot_hole = (
                    cq.Workplane("XY")
                    .workplane(offset=-2.0)
                    .center(plate_x, fy)
                    .circle(cfg.COVER_BOLT_HOLE_DIA / 2.0)
                    .extrude(10.0)
                )
                pad = pad.cut(foot_hole)
            foot = pad if foot is None else foot.union(pad)
        piece = plate.union(housing).union(foot)
        stand = piece if stand is None else stand.union(piece)

    # Chain: tangent loop band between cog (r28) and chainring (r90) pitch radii
    chain_outer = _belt_loop(
        chain_plane_x - 4.0, 8.0,
        shaft_cy, shaft_cz, cfg.PEDAL_COG_OD / 2.0 + 4.0,
        crank_cy, crank_cz, ring_r + 4.0,
    )
    chain_inner = _belt_loop(
        chain_plane_x - 6.0, 12.0,
        shaft_cy, shaft_cz, cfg.PEDAL_COG_OD / 2.0 - 4.0,
        crank_cy, crank_cz, ring_r - 4.0,
    )
    chain = chain_outer.cut(chain_inner)

    return {
        "pedal_crankset": crankset.val(),
        "pedal_stand": stand.val(),
        "drum_sprocket": drum_sprocket.val(),
        "drive_chain": chain.val(),
    }


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    parts = build_pedal_drive()
    show(
        *parts.values(),
        names=list(parts.keys()),
        colors=["gray", "steelblue", "crimson", "black"],
        reset_camera=Camera.RESET,
    )
