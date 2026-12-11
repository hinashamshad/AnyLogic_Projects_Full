"""Compare an AnyLogic run of Bank_Queue with the Python reference.

Reads  ../results/anylogic/bank_simulation_hourly.csv   (written by the model, one row per model hour)
       ../results/reference/des_reference_hourly_summary.csv
Writes ../results/anylogic/comparison_with_reference.csv and prints a verdict per metric.

The reference band is mean +/- 3 standard deviations over 20 replications of the reference.
One AnyLogic run is one replication, so a value outside the band is a reason to look, not proof of an error.
"""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
AL = ROOT / "results" / "anylogic" / "bank_simulation_hourly.csv"
REF = ROOT / "results" / "reference" / "des_reference_hourly_summary.csv"
METRICS = ["teller_utilization", "atm_queue_mean", "time_in_system_mean_min", "balk_atm", "balk_tellers",
           "arrived", "to_atm", "left_after_atm", "atm_to_tellers"]


def main():
    if not AL.exists():
        sys.exit(f"No AnyLogic output yet: run the Simulation experiment so that it writes {AL}")
    al = pd.read_csv(AL).drop_duplicates("time_min", keep="last")
    ref = pd.read_csv(REF)
    rows = []
    for t in sorted(set(al.time_min.round()) & set(ref.time_min.round())):
        a = al[al.time_min.round() == t].iloc[-1]; r = ref[ref.time_min.round() == t].iloc[0]
        for m in METRICS:
            lo = r[f"{m}_mean"] - 3 * r[f"{m}_std"]; hi = r[f"{m}_mean"] + 3 * r[f"{m}_std"]
            rows.append(dict(time_min=t, metric=m, anylogic=a[m], reference_mean=r[f"{m}_mean"],
                             band_low=lo, band_high=hi, inside_band=bool(lo <= a[m] <= hi)))
    out = pd.DataFrame(rows)
    out.to_csv(AL.parent / "comparison_with_reference.csv", index=False)
    last = out[out.time_min == out.time_min.max()]
    print(f"Comparison at the last common hour (t = {out.time_min.max():.0f} min):")
    print(last[["metric", "anylogic", "reference_mean", "band_low", "band_high", "inside_band"]].round(3).to_string(index=False))
    # routing shares, which do not depend on time
    a = al.iloc[-1]
    print(f"\nRoute check: share to ATM = {a.to_atm / max(1, a.arrived):.3f} (expected 0.5); "
          f"share leaving after ATM = {a.left_after_atm / max(1, a.left_after_atm + a.atm_to_tellers):.3f} (expected 0.7)")


if __name__ == "__main__":
    main()
