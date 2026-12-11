# Wind_Turbine_Maintenance: agent-based maintenance model (AnyLogic)

The course lab *10 智能体建模 · 风力涡轮机维护实验* as a complete AnyLogic project:
- 10 turbines, 5 trucks and 2 helicopters in a 100 × 60 km area;
- turbine and transport statecharts, typed service requests and two FIFO dispatch queues;
- a one-year run and a 1/2/3-helicopter comparison with 10 replications each;
- CSV result export, reference results and validation tools.

> **Status.** No one has opened, built or run `model/Wind_Turbine_Maintenance.alp` in AnyLogic yet, because AnyLogic was not installed where it was produced. It has passed the static checks in `build/` (XML structure, plus compiling all of its Java code against API stubs). Those checks are not an AnyLogic build. Use `documentation/VALIDATION_PLAN.md` to record the first real run.

## Folder layout

| Folder | Contents |
|---|---|
| `model/` | `Wind_Turbine_Maintenance.alp`: single-file ALP (AlpVersion 8.3.1; opens in AnyLogic 8.3 or newer), no external assets |
| `data/` | `parameters.csv`, `source_conflicts.csv`, `source/` (copies of both lab PDFs, the guide's Python reference program, the mind map and the exercise sheet) |
| `documentation/` | Model description with statechart diagrams, run guide, validation plan, sources and assumptions |
| `results/anylogic/` | Empty until you run the model; the model writes its CSV output here |
| `results/reference/` | The guide's own Python program and a request-tracking version of it, run over 20 seeds (labelled as Python references), with a figure |
| `results/validation_record.csv` | Table to fill in after the first AnyLogic run |
| `scripts/` | `build_model.py`, `run_static_checks.py`, `wind_reference.py`, `compare_with_reference.py` |
| `build/` | `BUILD.md`, static check report, generated Java used by the check, checksums |
| `tools/` | `alplib.py`, `check_alp.py`, `requirements.txt` |

## Quick start

1. Open `model/Wind_Turbine_Maintenance.alp`, then **Build** (F7).
2. Run **Simulation**: 8760 h, shown at 100 model hours per second. Turbines are green (operating), yellow (scheduled service pending) or red (failed).
3. Run **HelicopterComparison** and press **Run**: 3 fleet sizes × 10 replications × 8760 h. The results table fills in as runs finish.
4. Run `python scripts/compare_with_reference.py`.

## Expected results (Python references, 20 one-year runs, 5 trucks)

| Helicopters | Guide's program: mean failure-to-repair (h) | Same program with this model's request tracking (h) |
|---|---|---|
| 1 | 21.822 | 22.708 |
| 2 | 15.272 | 15.720 |
| 3 | 14.772 | 15.232 |

The time drops sharply from 1 to 2 helicopters and barely changes from 2 to 3. Helicopter utilization falls from about 0.57 to 0.29 to 0.19; truck utilization is about 0.06.
