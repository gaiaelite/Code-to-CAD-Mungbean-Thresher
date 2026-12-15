"""Budget prototype profile (PHP 40k build space).

The budget machine is a scope subset of the main registry - the same parts,
fewer of them - priced from pricing/price_book_budget.csv. The premium outputs
are preserved (git tag premium-v1); the budget profile only writes to
docs/budget/ and thresher_cad/freecad_live_budget/ (see docs/budget-prototype.md).
"""

# Registry keys left out of the budget build: stationary test mule, so no
# transport carriage; cyclone separator deferred; shaft-end guard deferred.
BUDGET_EXCLUDE_PARTS = (
    "carriage_subframe",
    "trailer_wheels",
    "jack_stands",
    "shaft_end_guard",
    "cyclone",
)

# Extra BOM-only keys left out (hardware belonging to the omitted parts).
BUDGET_EXCLUDE_BOM = BUDGET_EXCLUDE_PARTS + ("hw_acme_rod",)
