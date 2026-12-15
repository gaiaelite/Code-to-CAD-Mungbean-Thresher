# Standard prototype (PHP 70k ceiling) — build space

The middle tier: the **full premium machine scope** (all 25 registry parts -
carriage, cyclone + blower, guards, jacks, VFD) at mid-market component prices,
targeting the PHP 70,000 ceiling. It sits between the budget test mule
(PHP 35k) and the premium build (PHP 100k, tag `premium-v1`).

## Outputs
```powershell
.\.venv\Scripts\python.exe thresher_cad\export_bom.py --profile standard
```
| File | Contents |
|---|---|
| `docs/standard/bom.md`, `docs/standard/bom.csv` | 35 rows with unit prices and line costs |
| `docs/standard/fabrication-cost.csv` | cost summary |
| `pricing/price_book_standard.csv` | standard-tier prices |
| `pricing/labor_model_standard.csv` | 20 h welder, 8 h machinist, 10 h assembly, 2 h paint |

The assembly is the same full geometry as premium (`freecad_live/`), so no
separate staging is needed. The standard build is the first to carry the
cyclone + negative-pressure blower **patent feature**, included here after the
budget field findings are analysed. The premium BOM (`docs/bom.*`) and the
budget BOM (`docs/budget/*`) are separate profiles and are never overwritten.

## Tier comparison
| | Budget | **Standard** | Premium |
|---|---|---|---|
| Scope | 19 parts (no carriage/cyclone/blower) | **all 25 parts** | all 25 parts |
| Steel | ₱45/kg | **₱50/kg** | ₱58/kg |
| Motor / VFD | 1 HP + basic VFD | **1.5 kW inverter-duty + ₱10k cabinet** | 2 HP + ₱29k cabinet |
| Blower | ₱1,800 | **₱3,000** | ₱5,000 |
| Total | ₱35,408.74 | **₱66,136.41** | ₱100,339.79 |

The ceiling margin (~₱4k) is kept as contingency - owner decision - rather than
spent on a better blower.

## Upgrade path toward premium
1. Better blower / cyclone sealing (airflow is the first performance limit).
2. Inverter-duty motor + a proper IP54 VFD cabinet with EMI filter and E-stop.
3. Genuine bearings and seals for service life.
4. Paint system and guards finish.
