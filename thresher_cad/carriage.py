"""Detachable two-wheel transport carriage (Phase 7, owner options Q15-Q17).

Front-towed (toward -Y/operator side), rigid axle, bolt-on subframe. The
carriage lifts the machine by CARRIAGE_LIFT (350 mm) for transport; all
carriage geometry here is in GROUND coordinates (machine frame bottom at
Z=CARRIAGE_LIFT). Integrated in the main electric-motor assembly registry;
verified by tests/check_carriage.py (pedal/engine prototypes are archived
separately in prototypes/phase2_variants/).

Returns are in MACHINE coordinates (frame bottom at Z=0, ground at
Z=-CARRIAGE_LIFT) so the carriage integrates into the main assembly under
the unlifted frame; internally it is built in ground coordinates.

Placement basis (computed from modeled masses):
  - total mass ~501 kg, CG at machine (582, 480, 1074)
  - axle at Y=555 (75 mm behind CG) -> tongue load ~31 kg (~6%)
  - wheels Ø610 (commercial 13 in tire-and-rim) at X=-120/+1120 clear the
    frame, motor legs and pulley; saddle height follows the wheel radius
"""

import math

import cadquery as cq
import config as cfg
from cq_helpers import angle_beam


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


def build_carriage():
    lift = cfg.CARRIAGE_LIFT
    axle_y = cfg.CARRIAGE_AXLE_Y
    wheel_r = cfg.TRAILER_WHEEL_DIA / 2.0
    axle_z = wheel_r  # ground frame: axle centre at wheel radius height

    # --- Subframe: bearer rails (top legs at lift height), axle beam, saddles
    subframe = None

    def add(piece):
        nonlocal subframe
        subframe = piece if subframe is None else subframe.union(piece)

    for rail_x in cfg.CARRIAGE_SADDLE_XS:
        rail_len = 860.0
        rail = angle_beam(cfg.ANGLE_LEG, rail_len, cfg.ANGLE_LEG, "Y", ("-", "-")).translate(
            (rail_x, 350.0, lift - cfg.ANGLE_LEG / 2.0)
        )
        # Saddle-bolt holes vertical through the rail top leg, aligned with
        # the frame bottom-beam holes (frame coords Y=25/725 -> ground same Y)
        for by in (25.0, 725.0):
            hole = (
                cq.Workplane("XY")
                .workplane(offset=lift - 7.0)
                .center(rail_x, by)
                .circle(6.5)
                .extrude(14.0)
            )
            rail = rail.cut(hole)
        add(rail)

    axle_beam = _cylinder_x(-100.0, 1200.0, 25.0, axle_y, axle_z)  # Ø50 solid round axle
    add(axle_beam)
    # Saddle height bridges the axle beam to the bearer-rail underside, so it
    # follows the commercial wheel size (rail bottom = lift - ANGLE_LEG).
    saddle_h = max(30.0, (lift - cfg.ANGLE_LEG + 5.0) - (axle_z - 5.0))
    for saddle_x in cfg.CARRIAGE_SADDLE_XS:
        saddle = cq.Workplane("XY").box(80.0, 80.0, saddle_h).translate(
            (saddle_x, axle_y, axle_z - 5.0 + saddle_h / 2.0)
        )
        add(saddle)

    # --- Drawbar: A-frame arms from the bearer-rail front ends to the coupler
    for rail_x in cfg.CARRIAGE_SADDLE_XS:
        start = (rail_x, -80.0)
        end = (cfg.L / 2.0, cfg.COUPLER_Y)
        length = math.hypot(end[0] - start[0], end[1] - start[1])
        angle = math.degrees(math.atan2(start[0] - end[0], end[1] - start[1]))
        arm = (
            angle_beam(cfg.ANGLE_LEG, length, cfg.ANGLE_LEG, "Y", ("-", "-"))
            .rotate((0, 0, 0), (0, 0, 1), angle)
            .translate(((start[0] + end[0]) / 2.0, (start[1] + end[1]) / 2.0, lift - 25.0))
        )
        add(arm)

    # Coupler: mounting plate + housing + Ø50 socket ring at hitch height
    coupler_plate = cq.Workplane("XY").box(120.0, 170.0, 10.0).translate(
        (cfg.L / 2.0, cfg.COUPLER_Y, cfg.COUPLER_Z - 20.0)
    )
    coupler_body = cq.Workplane("XY").box(80.0, 120.0, 45.0).translate(
        (cfg.L / 2.0, cfg.COUPLER_Y + 30.0, cfg.COUPLER_Z - 22.5)
    )
    socket = (
        cq.Workplane("XY")
        .workplane(offset=cfg.COUPLER_Z)
        .center(cfg.L / 2.0, cfg.COUPLER_Y)
        .circle(35.0)
        .circle(25.0)
        .extrude(20.0)
    )
    add(coupler_plate.union(coupler_body).union(socket))

    # --- Wheels: commercial 13 in tire-and-rim (Ø610) + steel rim + 4-stud hub
    rim_r = 13 * 25.4 / 2.0  # 13 in rim bead seat
    tyre_inner_r = rim_r + 18.0
    wheels = []
    for wheel_cx in (-120.0, 1120.0):
        tyre = _annulus_x(
            wheel_cx - cfg.TRAILER_WHEEL_WIDTH / 2.0,
            cfg.TRAILER_WHEEL_WIDTH,
            wheel_r,
            tyre_inner_r,
            axle_y,
            axle_z,
        )
        rim = _cylinder_x(wheel_cx - 45.0, 90.0, rim_r + 5.0, axle_y, axle_z)
        hub = _cylinder_x(wheel_cx - 60.0, 120.0, 57.0, axle_y, axle_z)
        for k in range(4):  # 4-stud hub, 100 mm PCD
            ang = math.radians(45.0 + 90.0 * k)
            stud = _cylinder_x(wheel_cx - 65.0, 130.0, 7.0,
                               axle_y + 50.0 * math.cos(ang), axle_z + 50.0 * math.sin(ang))
            hub = hub.cut(stud)
        # Stepped stub spindle: Ø40 root -> Ø30 bearing seat -> Ø20 thread + nut
        d = -1.0 if wheel_cx < 0 else 1.0
        axle_end = wheel_cx - d * 20.0

        def spindle_seg(start, length, radius):
            x0 = start if d > 0 else start - length
            return _cylinder_x(x0, length, radius, axle_y, axle_z)

        root = spindle_seg(axle_end, 30.0, 20.0)
        seat = spindle_seg(axle_end + d * 30.0, 50.0, 15.0)
        thread = spindle_seg(axle_end + d * 80.0, 20.0, 10.0)
        nut = spindle_seg(axle_end + d * 88.0, 12.0, 17.5)
        wheels.append(
            tyre.union(rim).union(hub).union(root).union(seat).union(thread).union(nut)
            .translate((0, 0, -lift)).val()
        )
    wheel_compound = cq.Compound.makeCompound(wheels)

    # --- Jack stands at the frame corners (parked position: feet on ground,
    # tops contacting the lifted frame post bottoms at Z=lift). Fabricated
    # in-house: 2 in BI pipe outer post, 1-1/4 in inner pipe, Ø20
    # trapezoidal Acme rod + nut (the rod/nut are a BOM hardware line).
    outer_r, outer_id = 60.3 / 2.0, 52.5 / 2.0   # 2 in BI pipe
    inner_r, inner_id = 42.2 / 2.0, 35.0 / 2.0   # 1-1/4 in BI pipe
    jacks = []
    for jx, jy in ((25.0, 25.0), (975.0, 25.0), (25.0, 725.0), (975.0, 725.0)):
        outer = (
            cq.Workplane("XY").circle(outer_r).circle(outer_id).extrude(200.0)
            .translate((jx, jy, lift - 200.0))
        )
        inner = (
            cq.Workplane("XY").circle(inner_r).circle(inner_id).extrude(250.0)
            .translate((jx, jy, lift - 290.0))
        )
        foot = cq.Workplane("XY").cylinder(6.0, 50.0).translate((jx, jy, 3.0))
        collar = (
            cq.Workplane("XY").circle(27.5).circle(10.0).extrude(20.0)
            .translate((jx, jy, lift - 20.0))
        )
        handle = _cylinder_x(jx - 80.0, 160.0, 7.0, jy, lift - 10.0)
        jacks.append(
            outer.union(inner).union(foot).union(collar).union(handle)
            .translate((0, 0, -lift)).val()
        )
    jack_compound = cq.Compound.makeCompound(jacks)

    return {
        "carriage_subframe": subframe.translate((0, 0, -lift)).val(),
        "trailer_wheels": wheel_compound,
        "jack_stands": jack_compound,
    }


if __name__ == "__main__":
    from ocp_vscode import show, Camera

    parts = build_carriage()
    show(
        *parts.values(),
        names=list(parts.keys()),
        colors=["steelblue", "black", "darkorange"],
        reset_camera=Camera.RESET,
    )
