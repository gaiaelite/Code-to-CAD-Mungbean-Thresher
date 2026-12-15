# Research team update - mungbean thresher

We started from a simple question - how do we free mungbean kernels from dry pods without beating them out by hand? - and turned it into a parametric CadQuery machine: a 500 mm perforated drum around a 50 mm spiked shaft, a 6 mm deck and hopper, an enclosed discharge that keeps shaft-seal dust out of the bean stream, a winnowing hood, a cyclone with a negative-pressure suction blower, and a towing carriage - all wired through one assembly registry and guarded by geometry gates. Every dimension now lives in config.py, every part has a canonical name, and the same generator produces three builds: a PHP 35k budget mule (stationary, cam-shaken screen, no cyclone or blower), a PHP 66k standard machine that first carries the cyclone + negative-pressure blower - our patent feature - and the PHP 100k premium reference (tag premium-v1) kept for comparison. We are doing this because we cannot afford to guess: the budget build goes to the field first, its results get tabulated and analysed, and the standard build is designed from what we actually measure, with premium materials only once the design is proven. It is relevant now because mungbean is still threshed by hand or with borrowed rice machines in Central Luzon, and a smallholder-scale thresher that can be built and repaired locally decides whether a harvest pays or is lost to time, weather and post-harvest losses.

## Builds at a glance

| Build | Registry parts | Modeled volume | Modeled massed mass | Fabrication cost |
|---|---:|---:|---:|---:|
| **Premium** (`premium-v1`) | 25 | 0.1796 m³ (179,552,271 mm³) | 437.7 kg (420.4 kg fabricated) | PHP 100,339.79 |
| **Standard** | 25 | same geometry as premium | same | PHP 66,136.41 |
| **Budget** | 19 | 0.0692 m³ (69,231,941 mm³) | 329.9 kg (312.6 kg fabricated) | PHP 35,408.74 |

Massed mass excludes bought-unit envelopes whose mass is still TBD (motor, blower, wheels, jack stand internals). Costs come from `pricing/` price books and are gated by `tests/check_bom_cost.py`.

## Isometric views

Premium: ![Premium isometric](exports/views/iso.svg) - [opens iso.svg](exports/views/iso.svg)

Budget: ![Budget isometric](exports/budget/views/iso.svg) - [opens iso.svg](exports/budget/views/iso.svg)

## Basic workflow

**Machine flow:** feed (hopper -> 500 mm throat grate) -> thresh (perforated drum + spiked shaft) -> discharge and dust isolation (exit funnel + baffles) -> winnow (screen in the aspirator hood) -> cyclone + negative-pressure blower (patent feature) -> clean bean outlet.

**Development flow:** budget build -> field test (shelling efficiency, kernel damage, throughput, losses, bridging, wear) -> tabulated findings -> standard build -> premium materials once the standard proves the design.
