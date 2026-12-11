"""Compare AnyLogic output of Wind_Turbine_Maintenance with the Python references.

Reads (written by the model into ../results/anylogic/):
  wind_helicopter_comparison_runs.csv   HelicopterComparison experiment, one row per replication
  wind_simulation_daily.csv             Simulation experiment, one row per model day
Compares with ../results/reference/tracked_logic_reference_summary.csv (same rules as the model)
and guide_python_reference_summary.csv (the guide's program, which lets a truck end a failure).

Main check (from the guide): the mean failure-to-repair time drops sharply from 1 to 2 helicopters
and changes little from 2 to 3. Exact values depend on random turbine positions and seeds.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "results" / "anylogic"; R = ROOT / "results" / "reference"
COLS = ["mean_failure_to_repair_h", "downtime_share", "helicopter_utilization", "truck_utilization"]


def main():
    done = False
    f = A / "wind_helicopter_comparison_runs.csv"
    if f.exists():
        done = True
        al = pd.read_csv(f)
        s = al.groupby("helicopters")[COLS].agg(["mean", "count"]); s.columns = [f"{a}_{b}" for a, b in s.columns]
        tr = pd.read_csv(R / "tracked_logic_reference_summary.csv").query("trucks == 5").set_index("helicopters")
        gd = pd.read_csv(R / "guide_python_reference_summary.csv").query("trucks == 5").set_index("helicopters")
        rows = []
        for h in sorted(s.index):
            for c in COLS:
                rows.append(dict(helicopters=h, metric=c, anylogic_mean=s.loc[h, f"{c}_mean"], runs=int(s.loc[h, f"{c}_count"]),
                                 tracked_reference=tr.loc[h, f"{c}_mean"] if h in tr.index else None,
                                 guide_reference=gd.loc[h, f"{c}_mean"] if h in gd.index else None))
        out = pd.DataFrame(rows); out.to_csv(A / "comparison_with_reference.csv", index=False)
        print(out.round(3).to_string(index=False))
        m = s["mean_failure_to_repair_h_mean"]
        if {1, 2, 3} <= set(m.index):
            print(f"\nDirection check: drop 1->2 = {m[1] - m[2]:.1f} h, drop 2->3 = {m[2] - m[3]:.1f} h "
                  f"-> {'matches the guide' if (m[1] - m[2]) > 3 * max(0.1, m[2] - m[3]) else 'check'}")
    f = A / "wind_simulation_daily.csv"
    if f.exists():
        done = True
        d = pd.read_csv(f)
        print(f"\nSimulation: {len(d)} daily rows to t = {d.time_h.max():.0f} h; final mean failure-to-repair "
              f"{d.mean_failure_to_repair_h.iloc[-1]:.1f} h over {int(d.repairs.iloc[-1])} repairs; "
              f"turbine count always 10: {bool(((d.operating + d.scheduled_service + d.failure) == 10).all())}")
    if not done:
        print("No AnyLogic output yet: run Simulation and/or HelicopterComparison first.")


if __name__ == "__main__":
    main()
