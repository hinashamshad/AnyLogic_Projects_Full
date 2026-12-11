# Reference results (Python, not AnyLogic)

An event-driven Python program that follows the same routing, capacities, service-time distributions and balking rule as the model (`scripts/bank_reference.py`, seeds 1–20).
These numbers show what the AnyLogic run should look like. They are not AnyLogic results.

![Reference figure](bank_reference_figure.png)

Python reference of the Bank_Queue rules, not AnyLogic output. 20 replications of 24 h from an empty bank. (a) Teller utilization averaged from t = 0, mean over replications, band = min to max. (b) Cumulative customers who left because the teller queue (20) or the ATM queue (15) was full, mean over replications. (c) Time in system of every served customer, all replications pooled, 2-min bins.

## Files
- `des_reference_hourly_runs.csv`: one row per replication and model hour, same columns as the model's CSV (no current queue sizes)
- `des_reference_hourly_summary.csv`: mean and standard deviation over the 20 replications for each hour
- `des_reference_time_in_system_samples.csv`: time in system of every served customer
- `bank_reference_figure.png`: the figure above

Reproduce: `python ../../scripts/bank_reference.py` (writes into this folder).
