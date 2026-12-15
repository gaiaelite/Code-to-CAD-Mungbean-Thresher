"""PHASE 2 PROTOTYPE — INCUBATED/FROZEN (see prototypes/phase2_variants/README.md).

Pedal / bicycle drive variant (Phase 7, Amendment 14 two-stage drive).

A detachable stationary-bicycle trainer module (bicycle frame triangle on
floor stands, wheel removed) carries the crankset and rear hub. Stage 1:
44T chainring -> 16T rear-hub cluster cog (standard bike chain). Stage 2:
24T output sprocket coaxial on the rear hub -> chain to the 12T drum cog on
the drum shaft stub. Overall ratio (44/16)x(24/12) = 5.5x (~385 rpm drum
speed at a 70 rpm cadence). Not part of the main assembly - build/verify
standalone (prototypes/phase2_variants/check_variants.py) or via
main_assembly_pedal.py (same folder). Incubated for Phase 2 prototype testing:
excluded from CI, the main geometry gate, BOM and exports; do not edit for
main-assembly changes.
"""

import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "thresher_cad"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import cadquery as cq
import config as cfg
from motor_mount import _belt_loop

_BB_Y, _BB_Z = cfg.PEDAL_BB_Y, cfg.PEDAL_BB_Z
_HUB_Y, _HUB_Z = cfg.PEDAL_HUB_Y, cfg.PEDAL_HUB_Z
_BIKE_CHAIN_PLANE_X = 1068.0   # chainring/cluster centre plane
_OUTPUT_PLANE_X = 1102.0       # output sprocket/drum cog centre plane


def _pitch_r(teeth):
    return 12.7 / (2.0 * math.sin(math.pi / teeth))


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


def _tube(p1, p2, radius):
    a, b = cq.Vector(*p1), cq.Vector(*p2)
    d = b - a
    solid = cq.Solid.makeCylinder(radius, d.Length, a, d.normalized())
    return cq.Workplane("XY").newObject([solid])


def build_pedal_drive():
    shaft_cy, shaft_cz = cfg.W / 2.0, cfg.CYL_CENTER_Z

    # --- Drum cog + adapter hub (unchanged interface, cog at output plane)
    hub = _annulus_x(1060.0, 50.0, 35.0, cfg.SHAFT_R, shaft_cy, shaft_cz)
    cog = _annulus_x(
        _OUTPUT_PLANE_X - 4.0, 8.0, cfg.PEDAL_COG_OD / 2.0, 15.0, shaft_cy, shaft_cz
    )
    drum_sprocket = hub.union(cog)

    # --- Crankset at the bottom bracket (chainring at the bike chain plane)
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
    chainring = chainring.translate((_BIKE_CHAIN_PLANE_X, _BB_Y, _BB_Z))

    axle = _cylinder_x(_BIKE_CHAIN_PLANE_X - 100.0, 200.0, 12.0, _BB_Y, _BB_Z)
    crankset = chainring.union(axle)
    for arm_x, arm_angle, spindle_dir in ((1175.0, -60.0, 1), (1009.0, 120.0, -1)):
        arm = (
            cq.Workplane("XY")
            .box(14.0, cfg.PEDAL_CRANK_ARM, 24.0)
            .translate((0, cfg.PEDAL_CRANK_ARM / 2.0, 0))
            .rotate((0, 0, 0), (1, 0, 0), arm_angle)
            .translate((arm_x, _BB_Y, _BB_Z))
        )
        crankset = crankset.union(arm)
        end_y = _BB_Y + cfg.PEDAL_CRANK_ARM * math.cos(math.radians(arm_angle))
        end_z = _BB_Z + cfg.PEDAL_CRANK_ARM * math.sin(math.radians(arm_angle))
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

    # --- Rear hub assembly: axle + shell + cluster cog + output sprocket
    rear_hub = _cylinder_x(1000.0, 170.0, 9.0, _HUB_Y, _HUB_Z)
    rear_hub = rear_hub.union(_annulus_x(1040.0, 90.0, 30.0, 9.0, _HUB_Y, _HUB_Z))
    cluster = _annulus_x(
        _BIKE_CHAIN_PLANE_X - 6.0, 12.0, _pitch_r(cfg.PEDAL_CLUSTER_TEETH), 20.0,
        _HUB_Y, _HUB_Z,
    )
    output = _annulus_x(
        _OUTPUT_PLANE_X - 4.0, 8.0, _pitch_r(cfg.PEDAL_OUTPUT_TEETH), 20.0,
        _HUB_Y, _HUB_Z,
    )
    rear_hub = rear_hub.union(cluster).union(output)

    # --- Bicycle trainer module: frame tubes + BB shell + stands + saddle/bar
    cx = 1085.0  # bike centre plane (frame tubes); bike reversed to face +Y
    bb = (cx, _BB_Y, _BB_Z)
    head_bot = (cx, 1340.0, 800.0)
    head_top = (cx, 1370.0, 900.0)
    seat_top = (cx, 810.0, 880.0)
    hub_l = (cx - 65.0, _HUB_Y, _HUB_Z)
    hub_r = (cx + 65.0, _HUB_Y, _HUB_Z)
    trainer = _annulus_x(1040.0, 90.0, 27.0, 12.0, _BB_Y, _BB_Z)  # BB shell
    for p1, p2, r in [
        (bb, head_bot, 16.0),          # down tube
        (head_top, seat_top, 16.0),    # top tube
        (bb, seat_top, 16.0),          # seat tube
        (head_bot, head_top, 18.0),    # head tube
        (seat_top, hub_l, 8.0), (seat_top, hub_r, 8.0),   # seat stays
        ((cx - 45.0, _BB_Y, _BB_Z), hub_l, 8.0),          # chain stays
        ((cx + 45.0, _BB_Y, _BB_Z), hub_r, 8.0),
        (head_bot, (cx, 1520.0, 250.0), 14.0),            # fork
        (seat_top, (cx, 790.0, 940.0), 12.0),             # seat post (saddle front side)
        (head_top, (cx, 1400.0, 980.0), 12.0),            # stem
    ]:
        trainer = trainer.union(_tube(p1, p2, r))
    # (handlebar omitted from the envelope: it would foul the frame chute-
    # support bar at X=1000; the stem stub above marks the bar clamp point)
    trainer = trainer.union(
        cq.Workplane("XY").box(140.0, 260.0, 40.0).translate((cx, 780.0, 960.0))
    )  # saddle (front side of BB, bike reversed)

    # Stands: BB pedestal, rear-dropout plates, front-axle post; bolted feet
    trainer = trainer.union(
        cq.Workplane("XY").box(60.0, 60.0, cfg.PEDAL_BB_Z - 27.0).translate(
            (cx, _BB_Y, (cfg.PEDAL_BB_Z - 27.0) / 2.0)
        )
    )
    trainer = trainer.union(
        cq.Workplane("XY").box(160.0, 260.0, 6.0).translate((cx, _BB_Y, 3.0))
    )
    for plate_x in (cx - 68.0, cx + 68.0):
        plate = (
            cq.Workplane("XY")
            .box(6.0, 90.0, _HUB_Z)
            .translate((plate_x, _HUB_Y, _HUB_Z / 2.0))
            .cut(_cylinder_x(plate_x - 8.0, 16.0, 10.0, _HUB_Y, _HUB_Z))
        )
        foot = cq.Workplane("XY").box(70.0, 260.0, 6.0).translate((plate_x, _HUB_Y, 3.0))
        trainer = trainer.union(plate).union(foot)
    trainer = trainer.union(
        cq.Workplane("XY").box(50.0, 50.0, 250.0).translate((cx, 1520.0, 125.0))
    )
    trainer = trainer.union(
        cq.Workplane("XY").box(140.0, 140.0, 6.0).translate((cx, 1520.0, 3.0))
    )

    # --- Chains: stage 1 bike chain (crank -> cluster), stage 2 (output -> cog)
    def _chain(x_start, thick, cy1, cz1, r1, cy2, cz2, r2):
        outer = _belt_loop(x_start, thick, cy1, cz1, r1 + 4.0, cy2, cz2, r2 + 4.0)
        inner = _belt_loop(x_start - 2.0, thick + 4.0, cy1, cz1, r1 - 4.0, cy2, cz2, r2 - 4.0)
        return outer.cut(inner)

    bike_chain = _chain(
        _BIKE_CHAIN_PLANE_X - 4.0, 8.0,
        _BB_Y, _BB_Z, _pitch_r(cfg.PEDAL_CHAIN_RING_TEETH),
        _HUB_Y, _HUB_Z, _pitch_r(cfg.PEDAL_CLUSTER_TEETH),
    )
    drive_chain = _chain(
        _OUTPUT_PLANE_X - 4.0, 8.0,
        shaft_cy, shaft_cz, _pitch_r(12),
        _HUB_Y, _HUB_Z, _pitch_r(cfg.PEDAL_OUTPUT_TEETH),
    )

    return {
        "pedal_crankset": crankset.val(),
        "bicycle_trainer": trainer.val(),
        "rear_hub": rear_hub.val(),
        "bike_chain": bike_chain.val(),
        "drive_chain": drive_chain.val(),
        "drum_sprocket": drum_sprocket.val(),
    }


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    parts = build_pedal_drive()
    show(
        *parts.values(),
        names=list(parts.keys()),
        colors=["steelblue", "slategray", "goldenrod", "black", "black", "crimson"],
        reset_camera=Camera.RESET,
    )
