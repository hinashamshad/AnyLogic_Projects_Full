# Bank_Queue: run guide

## Requirements
- AnyLogic 8.3 or newer (8.9 recommended). PLE (free), University or Professional all work; the model stays within PLE limits.
- Keep the project folder as it is: the model writes CSV files to `../results/anylogic/` relative to `model/`.
- Optional, for the scripts: Python 3.8+ with `tools/requirements.txt`; a Java JDK for `scripts/run_static_checks.py`.

## Open and build
1. **File → Open** and choose `model/Bank_Queue.alp`. If AnyLogic offers to update the model to the current format, accept it, then **File → Save**.
2. Press **Build** (F7). The Problems view should be empty. If it is not, note the message in `results/validation_record.csv`.

## Run
- Experiments: **Simulation** (runs until you stop it; the counters and CSV update every model hour).
- To run one, right-click the experiment in the Projects view and choose **Run**, or pick it from the Run (▶) menu.
- The first CSV write prints the absolute output path in the Console (`CSV results -> ...`).
- To turn CSV output off, set the Main parameter `exportCSV` to false.

## Output files (`results/anylogic/`)
- `bank_simulation_hourly.csv`: Simulation: one row per model hour, plus one per press of "Export results to CSV now"

Each new run of the same experiment overwrites its file. Copy files you want to keep, for example into `results/anylogic/run_<date>/`.

## Compare and record
```
python scripts/compare_with_reference.py
```
Then fill in `results/validation_record.csv` using `documentation/VALIDATION_PLAN.md`.

## Rebuild the .alp from source (optional)
```
git clone --depth 1 https://github.com/nitman118/AnyLogic-Models.git
python scripts/build_model.py --refs AnyLogic-Models
python scripts/run_static_checks.py
```
See `build/BUILD.md`.
