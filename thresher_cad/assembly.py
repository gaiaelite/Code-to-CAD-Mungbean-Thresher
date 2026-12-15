"""Single assembly registry for the mungbean thresher (Phase 3).

This module is the one place that knows:
  - which builder produces which of the 17 parts (and in which order),
  - each part's canonical name (STEP filenames / FreeCAD manifest),
  - its CSS colour (FreeCAD manifest / OCP viewer) and RGBA colour (STEP/GLB),
  - the legacy display names used by the presentation/cutaway GLB exporters.

Consumers (main_assembly, export_step, render_views, export_presentation_3d,
export_cutaway_3d) must build through `build_parts()` / `assembly_entries()`
instead of maintaining their own builder-call and name/colour lists.
Add/remove/rename a part here only (plus its builder), and every consumer
picks it up. See AGENTS.md.

Builders return cq.Shape objects (or tuples thereof); build_parts()
normalises defensively via cq_helpers.to_shapes() and keys by PartSpec.key.
"""

from collections import Counter, namedtuple
from dataclasses import dataclass
from typing import Callable, Iterable, Optional

import cadquery as cq

from cq_helpers import to_shape, to_shapes  # noqa: F401  (re-exported)

from aspirator_hood import build_aspirator_hood
from carriage import build_carriage
from bearings import build_bearings
from cyclone_blower import build_cyclone_blower
from drum import build_drum_assembly
from exit_funnel import build_exit_funnel
from external_walls import build_external_walls
from frame import build_frame
from controls import build_controls
from funnel import build_funnel
from guards import build_guards
from motor_mount import build_motor_mount
from shaft_assembly import build_shaft_assembly
from surface_top import build_surface_top
from winnowing_screen import build_winnowing_screen

AssemblyEntry = namedtuple("AssemblyEntry", ["key", "shape", "name", "color"])


@dataclass(frozen=True)
class PartSpec:
    key: str
    name: str  # canonical: STEP filename + FreeCAD manifest
    builder: Callable
    index: int = 0  # position within the builder's return tuple
    color_css: str = ""
    color_rgba: tuple = (0.7, 0.7, 0.7, 1.0)
    presentation_name: Optional[str] = None  # GLB display name (presentation profile)
    cutaway_name: Optional[str] = None  # GLB display name (cutaway profile)
    presentation_rgba: Optional[tuple] = None  # presentation colour override


PART_SPECS = (
    PartSpec("frame", "SquareTubeFrame_WithBrackets", build_frame, 0,
             "steelblue", (0.27, 0.51, 0.71, 1.0), "SquareTubeFrame"),
    PartSpec("surface_top", "SurfaceTop_Punched", build_surface_top, 0,
             "burlywood", (0.87, 0.72, 0.53, 1.0)),
    PartSpec("drum", "DrumWithSquarePassage", build_drum_assembly, 0,
             "seagreen", (0.18, 0.55, 0.34, 1.0), "ThreshingDrum_Perforated"),
    PartSpec("end_covers", "EndCovers_20mm_55Bore_2x", build_drum_assembly, 1,
             "darkslategray", (0.18, 0.31, 0.31, 1.0), "DrumEndCovers_2x"),
    PartSpec("shaft_seals", "RotaryShaftSeals_PTFE_55OD_50ID_2x", build_drum_assembly, 2,
             "magenta", (0.85, 0.15, 0.65, 1.0), "RotaryShaftSeals_2x"),
    PartSpec("flange_bearings", "FlangeBearings_UCF210_2x", build_bearings, 0,
             "limegreen", (0.20, 0.80, 0.20, 1.0)),
    PartSpec("spiked_shaft", "SpikedShaft_50mm_1250Long", build_shaft_assembly, 0,
             "goldenrod", (0.85, 0.65, 0.13, 1.0), "SpikedRotorShaft"),
    PartSpec("pulley", "Pulley_300mmOD_Outside", build_shaft_assembly, 1,
             "crimson", (0.86, 0.08, 0.24, 1.0), "DrivenPulley_300mm"),
    PartSpec("funnel", "SquareFunnel_500to700", build_funnel, 0,
             "coral", (1.00, 0.50, 0.31, 1.0), "FeedHopper_Top"),
    PartSpec("exit_funnel", "ExitFunnel_1000x750_to_500x200", build_exit_funnel, 0,
             "darkorange", (1.00, 0.55, 0.00, 1.0), "ExitChute_WithBaffles", "ExitChute_Cutaway"),
    PartSpec("external_walls", "ExternalWalls_3mm", build_external_walls, 0,
             "slategray", (0.44, 0.50, 0.56, 1.0), "ExternalWalls_Translucent", "ExternalWalls_Cutaway",
             (0.44, 0.50, 0.56, 0.25)),  # translucent in presentation so internals show
    PartSpec("aspirator_hood", "AspiratorHood_Z450_to_600", build_aspirator_hood, 0,
             "teal", (0.00, 0.50, 0.50, 1.0), "AspiratorHood", "AspiratorHood_Cutaway"),
    PartSpec("winnowing_screen", "WinnowingScreen_500x200", build_winnowing_screen, 0,
             "peru", (0.80, 0.52, 0.25, 1.0)),
    PartSpec("cyclone", "CycloneSeparator_200mm", build_cyclone_blower, 0,
             "mediumpurple", (0.58, 0.44, 0.86, 1.0), "CycloneSeparator"),
    PartSpec("blower", "SuctionBlower_200mm", build_cyclone_blower, 1,
             "orangered", (1.00, 0.27, 0.00, 1.0)),
    PartSpec("motor_bracket", "MotorMountBracket", build_motor_mount, 0,
             "steelblue", (0.27, 0.51, 0.71, 1.0)),
    PartSpec("motor_unit", "MotorAndDrivePulley_75mm", build_motor_mount, 1,
             "dimgray", (0.41, 0.41, 0.41, 1.0), "DriveMotorAndPulley"),
    PartSpec("v_belt", "VBelt_Drive", build_motor_mount, 2,
             "black", (0.12, 0.12, 0.12, 1.0)),
    # Transport carriage (Phase 7 Amendment 11 integration): build_carriage
    # returns a dict; to_shapes preserves its insertion order below.
    PartSpec("carriage_subframe", "CarriageSubframe", build_carriage, 0,
             "steelblue", (0.27, 0.51, 0.71, 1.0)),
    PartSpec("trailer_wheels", "TrailerWheels_560_2x", build_carriage, 1,
             "black", (0.10, 0.10, 0.10, 1.0)),
    PartSpec("jack_stands", "JackStands_4x", build_carriage, 2,
             "darkorange", (1.0, 0.55, 0.0, 1.0)),
    # Safety guards + electrical controls (2026-12-15): style D mixed
    # mesh/solid belt guard, shaft-end cup, G3 feed-throat bar grate,
    # control enclosure envelope. Guards builder returns a 3-tuple.
    PartSpec("belt_guard", "BeltGuard_MainDrive", build_guards, 0,
             "darkorange", (1.0, 0.55, 0.0, 1.0)),
    PartSpec("shaft_end_guard", "ShaftEndGuard_Left", build_guards, 1,
             "darkorange", (1.0, 0.55, 0.0, 1.0)),
    PartSpec("feed_throat_grate", "FeedThroatGrate_G3", build_guards, 2,
             "goldenrod", (0.85, 0.65, 0.13, 1.0)),
    PartSpec("control_enclosure", "ControlEnclosureAndDisconnects", build_controls, 0,
             "steelblue", (0.27, 0.51, 0.71, 1.0)),
)

PROFILES = ("canonical", "presentation", "cutaway")


# to_shape/to_shapes are imported from cq_helpers (top of file) and re-exported here for compatibility.


def _expected_counts(specs) -> Counter:
    return Counter(spec.builder for spec in specs)


def build_parts(keys: Optional[Iterable[str]] = None) -> dict:
    """Build parts (in PART_SPECS order) and return {key: cq.Shape}.

    Each builder is called at most once per invocation, even when several
    PartSpecs share it (drum/shaft/cyclone/motor tuples). Raises RuntimeError
    if a builder returns a different number of shapes than the registry
    expects for it, so a builder/registry mismatch fails loudly here rather
    than silently misaligning names downstream.
    """
    specs = PART_SPECS if keys is None else [s for s in PART_SPECS if s.key in set(keys)]
    # Expected counts always come from the full registry: a subset request
    # (e.g. only "cyclone" from build_cyclone_blower's 2-tuple) must not
    # make the builder's full return look like a mismatch.
    expected = _expected_counts(PART_SPECS)
    cache = {}
    parts = {}
    for spec in specs:
        if spec.builder not in cache:
            shapes = to_shapes(spec.builder())
            if len(shapes) != expected[spec.builder]:
                raise RuntimeError(
                    f"{spec.builder.__name__}: registry expects "
                    f"{expected[spec.builder]} shape(s), builder returned {len(shapes)}"
                )
            cache[spec.builder] = shapes
        parts[spec.key] = cache[spec.builder][spec.index]
    return parts


def _profile_name(spec, profile):
    if profile == "presentation":
        return spec.presentation_name or spec.name
    if profile == "cutaway":
        return spec.cutaway_name or spec.presentation_name or spec.name
    return spec.name


def _profile_color(spec, profile):
    if profile == "presentation" and spec.presentation_rgba is not None:
        return spec.presentation_rgba
    return spec.color_rgba


def assembly_entries(profile: str = "canonical", parts: Optional[dict] = None) -> list:
    """Return [AssemblyEntry(key, shape, name, rgba)] in canonical order.

    profile selects the name/colour set: "canonical" (STEP/FreeCAD names),
    "presentation" (presentation GLB aliases/colours), or "cutaway".
    `parts` may supply a prebuilt {key: shape} dict (e.g. cutaway transforms);
    otherwise all parts are built here.
    """
    if profile not in PROFILES:
        raise ValueError(f"unknown profile {profile!r}; expected one of {PROFILES}")
    if parts is None:
        parts = build_parts()
    return [
        AssemblyEntry(spec.key, parts[spec.key], _profile_name(spec, profile), _profile_color(spec, profile))
        for spec in PART_SPECS
        if spec.key in parts
    ]


def canonical_names() -> list:
    return [spec.name for spec in PART_SPECS]
