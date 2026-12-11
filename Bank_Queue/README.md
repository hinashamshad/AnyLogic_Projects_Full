# Bank_Queue: discrete-event bank model (AnyLogic, Process Modeling Library)

The course lab *05 离散事件建模 · 银行排队实验* as a complete AnyLogic project: one ATM and four tellers, with simple animation, statistics, CSV result export, reference results and validation tools.

> **Status.** No one has opened, built or run `model/Bank_Queue.alp` in AnyLogic yet, because AnyLogic was not installed where it was produced. It has passed the static checks in `build/` (XML structure, plus compiling all of its Java code against API stubs). Those checks are not an AnyLogic build. Use `documentation/VALIDATION_PLAN.md` to record the first real run.

## Folder layout

| Folder | Contents |
|---|---|
| `model/` | `Bank_Queue.alp`: the AnyLogic model, single-file ALP (AlpVersion 8.0.4; opens in AnyLogic 8.3 or newer), no external assets |
| `data/` | `parameters.csv` (every model input and its source), `source_conflicts.csv`, `source/` (copies of the lab guide, mind map and exercise sheet) |
| `documentation/` | Model description and diagrams, run guide, validation plan, sources and assumptions |
| `results/anylogic/` | Empty until you run the model; the model writes its CSV output here |
| `results/reference/` | Expected results from a Python reference of the same rules (labelled as such), with a figure |
| `results/validation_record.csv` | Table to fill in after the first AnyLogic run |
| `scripts/` | `build_model.py` (regenerates the .alp), `run_static_checks.py`, `bank_reference.py`, `compare_with_reference.py` |
| `build/` | `BUILD.md`, the static check report, the generated Java used by the check, and checksums |
| `tools/` | `alplib.py` (ALP writer), `check_alp.py` (static checker), `requirements.txt` |

## Quick start

1. Open `model/Bank_Queue.alp` in AnyLogic: **File → Open**. Keep the folder structure, because the model writes to `../results/anylogic/`.
2. **Build** (F7). Then run **Simulation**. The flowchart, ATM lamp, counters, charts and histogram animate.
3. Each model hour, `results/anylogic/bank_simulation_hourly.csv` gets a new row. The **Export results to CSV now** button also adds one.
4. Run `python scripts/compare_with_reference.py` to compare that file with the reference.

## What the model does

Customers arrive at 0.75 per minute. Half go to the ATM, which serves one customer at a time from a queue of at most 15 waiting customers, with service time triangular(1, 2, 4). After the ATM, 70% leave and 30% go on to the tellers. The tellers' queue holds 20 waiting customers; the 4 tellers serve with triangular(3, 5, 20) minutes. **A customer who finds a queue full leaves at once (balks) and is counted.**

The displays show:
- average ATM queue length;
- teller utilization;
- the time-in-system histogram;
- route counters and balk counters.

## Most important expected result

These figures come from the Python reference (`results/reference/`), not from AnyLogic. Over 20 replications of 24 h, teller utilization reaches about **0.99**, about **73** customers balk at the full teller queue, and about 2 balk at the ATM queue. With the guide's teller service times, the 4 tellers are overloaded. See `documentation/MODEL_DESCRIPTION.md`, section "Load check".
