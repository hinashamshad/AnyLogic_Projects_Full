"""Compare AnyLogic output of Bass_Diffusion with the Euler reference.

Reads (written by the model into ../results/anylogic/):
  bass_simulation_trajectory.csv   Simulation experiment, every 0.1 year
  bass_sweep_final.csv             AdEffectivenessSweep, one row per run
Compares with ../results/reference/euler_default_trajectory.csv and euler_sweep_final.csv.

AnyLogic and the reference use the same equations and the same Euler step, so differences
should be small (sampling instants can differ by one solver step). Conservation must hold exactly
up to rounding. If AdEffectiveness was changed with the button during the run, the trajectory
check no longer applies.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "results" / "anylogic"; R = ROOT / "results" / "reference"


def main():
    done = False
    f = A / "bass_simulation_trajectory.csv"
    if f.exists():
        done = True
        al = pd.read_csv(f); ref = pd.read_csv(R / "euler_default_trajectory.csv")
        cons = (al.total - 10000).abs().max()
        print(f"Simulation: {len(al)} rows to t = {al.time_year.max():.2f}; max |PotentialClients + Clients - 10000| = {cons:.3g}")
        if (al.ad_effectiveness != al.ad_effectiveness.iloc[0]).any():
            print("AdEffectiveness changed during the run (advertising button): skipping the trajectory comparison.")
        else:
            for col in ("clients", "potential_clients", "sales"):
                r = np.interp(al.time_year, ref.time_year, ref[col])
                print(f"  {col:18s} max |AnyLogic - reference| = {np.abs(al[col] - r).max():.3f}")
            k = al.sales.idxmax()
            print(f"  peak Sales: AnyLogic {al.sales[k]:.1f} at t = {al.time_year[k]:.1f}; reference "
                  f"{ref.sales.max():.1f} at t = {ref.time_year[ref.sales.idxmax()]:.1f}")
    f = A / "bass_sweep_final.csv"
    if f.exists():
        done = True
        al = pd.read_csv(f).drop_duplicates("ad_effectiveness", keep="last").sort_values("ad_effectiveness")
        ref = pd.read_csv(R / "euler_sweep_final.csv")
        m = al.round({"ad_effectiveness": 2}).merge(ref, on="ad_effectiveness", suffixes=("_anylogic", "_reference"))
        m["clients_t10_diff"] = m.clients_t10_anylogic - m.clients_t10_reference
        m.to_csv(A / "sweep_comparison_with_reference.csv", index=False)
        print(f"Sweep: {len(al)} runs. Clients at t=10 with AdEffectiveness 0: "
              f"{al.loc[al.ad_effectiveness.abs() < 1e-9, 'clients_t10'].tolist()} (expected [0.0])")
        print(f"  max |clients_t10 difference| over the sweep = {m.clients_t10_diff.abs().max():.3f}")
        print(f"  peak time falls with AdEffectiveness: {bool(m[m.ad_effectiveness > 0].time_of_max_sales_anylogic.is_monotonic_decreasing)}")
    if not done:
        print("No AnyLogic output yet: run Simulation and/or AdEffectivenessSweep first.")


if __name__ == "__main__":
    main()
