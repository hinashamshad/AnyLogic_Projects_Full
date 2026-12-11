# AnyLogic output

This folder is empty until the model runs. The model writes:
- `wind_simulation_daily.csv`: Simulation: every 24 model hours
- `wind_helicopter_comparison_runs.csv`: HelicopterComparison: one row per replication

After a run, `python ../../scripts/compare_with_reference.py` writes `comparison_with_reference.csv` here.
Everything in this folder comes from AnyLogic runs; nothing here was produced without AnyLogic.
