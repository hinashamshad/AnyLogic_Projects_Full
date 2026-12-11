# AnyLogic output

This folder is empty until the model runs. The model writes:
- `bass_simulation_trajectory.csv`: Simulation: every 0.1 year
- `bass_sweep_final.csv`: AdEffectivenessSweep: one row per run
- `bass_sweep_trajectories.csv`: AdEffectivenessSweep: Clients and Sales every 0.1 year of every run

After a run, `python ../../scripts/compare_with_reference.py` writes `comparison_with_reference.csv` here.
Everything in this folder comes from AnyLogic runs; nothing here was produced without AnyLogic.
