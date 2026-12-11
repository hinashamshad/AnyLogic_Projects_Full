# AnyLogic output

This folder is empty until the model runs. The model writes:
- `bank_simulation_hourly.csv`: Simulation: one row per model hour, plus one per press of "Export results to CSV now"

After a run, `python ../../scripts/compare_with_reference.py` writes `comparison_with_reference.csv` here.
Everything in this folder comes from AnyLogic runs; nothing here was produced without AnyLogic.
