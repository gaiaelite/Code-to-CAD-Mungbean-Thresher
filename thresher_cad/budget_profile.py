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


def frame_overrides():
    """Budget frame: no cyclone/blower rear structure or blower rails."""
    from frame import build_frame

    return {"frame": build_frame(include_blower_supports=False, include_rear_supports=False)}


def budget_volume_overrides():
    """Actual budget frame volume, so the BOM mass is not overstated by the
    members removed from the budget frame (the BOM otherwise uses premium golden)."""
    from frame import build_frame

    return {"frame": build_frame(include_blower_supports=False, include_rear_supports=False).Volume()}


def control_overrides():
    """Budget control station: small switch box + rotary switch + E-stop, no
    local motor disconnect (see controls.build_budget_controls)."""
    from controls import build_budget_controls

    return {"control_enclosure": build_budget_controls()}
