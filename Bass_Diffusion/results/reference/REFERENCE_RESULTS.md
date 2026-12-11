# Reference results (Python, not AnyLogic)

Euler integration with the same step as the model (0.001), sampled every 0.1 year (`scripts/bass_reference.py`). The model is deterministic, so AnyLogic should match this closely.
These numbers show what the AnyLogic run should look like. They are not AnyLogic results.

![Reference figure](bass_reference_figure.png)

Euler integration (step 0.001 year) of the model's equations in Python, not AnyLogic output. (a, b) Default parameters: AdEffectiveness 0.015, ContactRate 100, SalesFraction 0.011, TotalPopulation 10,000. (c) Time of peak Sales for AdEffectiveness 0.01 to 0.20; AdEffectiveness 0 never adopts, so it has no peak.

## Files
- `euler_default_trajectory.csv`: default parameters, every 0.1 year
- `euler_ad0_trajectory.csv`: AdEffectiveness = 0 from time zero
- `euler_sweep_final.csv`: one row per AdEffectiveness value: state at t = 10 and the Sales peak
- `euler_sweep_trajectories.csv`: the 21 sweep trajectories every 0.1 year
- `bass_reference_figure.png`: the figure above

Reproduce: `python ../../scripts/bass_reference.py` (writes into this folder).
