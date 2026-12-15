"""Budget prototype profile (PHP 40k build space).

The budget machine is a scope subset of the main registry - the same parts,
fewer of them - priced from pricing/price_book_budget.csv. The premium outputs
are preserved (git tag premium-v1); the budget profile only writes to
docs/budget/ and thresher_cad/freecad_live_budget/ (see docs/budget-prototype.md).
"""

# Registry keys left out of the budget build: stationary test mule, so no
# transport carriage; cyclone separator and suction blower deferred; shaft-end
# guard deferred.
BUDGET_EXCLUDE_PARTS = (
    "carriage_subframe",
    "trailer_wheels",
    "jack_stands",
    "shaft_end_guard",
    "cyclone",
    "blower",
)

# Extra BOM-only keys left out (hardware belonging to the omitted parts).
BUDGET_EXCLUDE_BOM = BUDGET_EXCLUDE_PARTS + ("hw_acme_rod", "hw_cable_blower")

# Budget component tier (the geometry is shared with premium).
BUDGET_MOTOR_KW = 0.75  # 1 HP budget motor

# BOM text for parts whose budget version differs from the premium description.
BUDGET_PART_TEXT = {
    "frame": {
        "notes": "Welded; budget frame - no cyclone/blower rear structure or rails",
    },
    "motor_unit": {
        "stock": f"1 HP ({BUDGET_MOTOR_KW:.2f} kW) motor + Ø{75:.0f} drive pulley",
        "notes": "Budget tier; VFD 1800 rpm setpoint -> drum 450 rpm, 35 Hz soft start",
    },
    "control_enclosure": {
        "stock": "Basic VFD + enclosure + E-stop (budget control station)",
        "notes": "Budget switch box (see controls.build_budget_controls); no local motor disconnect",
    },
    "aspirator_hood": {
        "notes": "Budget hood: no blower duct/collar; closed back with pod-discharge chute",
    },
    "winnowing_screen": {
        "notes": "Budget cam-driven oscillating Ø6 tray (rocker linkage + spring); pods retained by length and discharged at the back chute; Ø6 aperture - confirm with sample before batch cutting",
    },
}


def frame_overrides():
    """Budget frame: no cyclone/blower rear structure or blower rails."""
    from frame import build_frame

    return {"frame": build_frame(include_blower_supports=False, include_rear_supports=False)}


def hood_overrides():
    """Budget hood: no blower duct/collar, closed back with a pod chute."""
    from aspirator_hood import build_budget_aspirator_hood

    return {"aspirator_hood": build_budget_aspirator_hood()}


def screen_overrides():
    """Budget screen: sliding Ø6 tray driven by a cam on the drum shaft."""
    from winnowing_screen import build_budget_winnowing_screen

    return {"winnowing_screen": build_budget_winnowing_screen()}


def control_overrides():
    """Budget control station: small switch box + rotary switch + E-stop, no
    local motor disconnect (see controls.build_budget_controls)."""
    from controls import build_budget_controls

    return {"control_enclosure": build_budget_controls()}


def assembly_overrides():
    """All budget-only shape overrides, merged."""
    return {**frame_overrides(), **hood_overrides(), **screen_overrides(), **control_overrides()}


def budget_volume_overrides():
    """Actual budget volumes, so the BOM mass is not overstated by members that
    differ from the premium golden (trimmed frame, simplified hood, shaken screen)."""
    return {
        "frame": frame_overrides()["frame"].Volume(),
        "aspirator_hood": hood_overrides()["aspirator_hood"].Volume(),
        "winnowing_screen": screen_overrides()["winnowing_screen"].Volume(),
    }
