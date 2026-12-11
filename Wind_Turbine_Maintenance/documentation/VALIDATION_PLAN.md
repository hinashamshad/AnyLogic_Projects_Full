# Wind_Turbine_Maintenance: validation plan

Record each result in `results/validation_record.csv`. "Expected" values come from the guide or the Python references in `results/reference/`; they are not AnyLogic results.

## A. Opens and builds (not done yet)

| # | Check | Expected |
|---|---|---|
| A1 | Open `model/Wind_Turbine_Maintenance.alp` | Opens (may offer to update from AlpVersion 8.3.1); write down the AnyLogic version and edition |
| A2 | Build (F7) | No errors |
| A3 | Run **Simulation** | Centre in the middle; 10 turbines scattered; trucks and helicopters start at the centre |

## B. Behaviour (Simulation)

| # | Check | Expected |
|---|---|---|
| B1 | Scheduled service staggered | One turbine turns yellow about once a day during the first 10 days (the first requests are 24 h apart); a truck drives out and the turbine returns to green |
| B2 | Failures | Turbines turn red at random; a helicopter flies out |
| B3 | Request tracking | A turbine that fails while yellow stays red until a helicopter repairs it, even if the truck finishes first. After the repair it returns to yellow if its scheduled request is still open |
| B4 | FIFO queues | `queue_avia` > 0 only while both helicopters are busy; requests are served in arrival order |
| B5 | Turbine count | `operating + scheduled_service + failure = 10` in every row of `wind_simulation_daily.csv` |
| B6 | Mean failure-to-repair time after 8760 h | About 15–16 h for 2 helicopters (references: 15.272 guide program, 15.720 tracked) |

## C. HelicopterComparison (3 × 10 runs)

Reference means over 20 runs, 5 trucks (`results/reference/*_summary.csv`):

| Helicopters | Failure-to-repair (h), guide program | Failure-to-repair (h), tracked logic | Downtime share, tracked | Helicopter utilization, tracked |
|---|---|---|---|---|
| 1 | 21.822 | 22.708 | 0.084 | 0.565 |
| 2 | 15.272 | 15.720 | 0.060 | 0.291 |
| 3 | 14.772 | 15.232 | 0.058 | 0.194 |

**Required direction (guide):** a large drop from 1 to 2 helicopters, and almost no gain from the third. `scripts/compare_with_reference.py` prints both drops and the comparison table. Truck utilization should be about 0.06 (references: 0.061–0.063).

Absolute values depend on the random turbine positions and the seeds. Expect the AnyLogic means to be near the tracked-logic column, not equal to it.
