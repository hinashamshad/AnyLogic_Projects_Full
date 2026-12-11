# Reference results (Python, not AnyLogic)

`scripts/wind_reference.py` imports the guide's `参考结果复现程序.py` unchanged and calls its `simulate()` for each fleet and seed; it also runs a copy changed to this model's request tracking (changes marked `CHANGE`).
These numbers show what the AnyLogic run should look like. They are not AnyLogic results.

![Reference figure](wind_reference_figure.png)

Two Python references, not AnyLogic output: the lab guide's own program (grey) and a copy changed to this model's request tracking (blue). 20 one-year runs per fleet size, seeds 1–20, 5 trucks. Points are runs; black ticks are medians. (a) Mean failure-to-repair time. (b) Share of time helicopters are away from the base.

## Files
- `guide_python_reference_runs.csv`: the guide's program, one row per run (fleets 1/2/3 helicopters with 5 trucks, and 2 helicopters with 1 truck)
- `guide_python_reference_summary.csv`: mean, SD and count per fleet
- `tracked_logic_reference_runs.csv`: request-tracking version, one row per run, with failures, scheduled services and skipped schedules
- `tracked_logic_reference_summary.csv`: mean, SD and count per fleet
- `wind_reference_figure.png`: the figure above

Reproduce: `python ../../scripts/wind_reference.py` (writes into this folder).
