"""Python reference for Bank_Queue (NOT an AnyLogic run).

An event-driven re-implementation of the model's rules, used only to know what
numbers to expect when the AnyLogic model is run:
  arrivals Poisson 0.75 /min; 50 % to the ATM; ATM queue holds 15 waiting,
  ATM service triangular(1, 2, 4); after the ATM 70 % leave, 30 % go to the tellers;
  teller queue holds 20 waiting; 4 tellers, triangular(3, 5, 20);
  an arrival at a full queue leaves at once (balks) and is counted.

Writes to ../results/reference/:
  des_reference_hourly_runs.csv            one row per replication and hour
  des_reference_hourly_summary.csv         mean and std over replications per hour
  des_reference_time_in_system_samples.csv every served customer's time in system
  bank_reference_figure.png

Usage: python bank_reference.py [--reps 20] [--hours 24]
"""
import argparse, heapq
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "results" / "reference"


def bank(seed, T=1440.0, lam=0.75, p_atm=0.5, p_leave=0.7, atm_cap=15, tel_cap=20, n_tel=4):
    rng = np.random.default_rng(seed)
    tri = lambda a, c, b: rng.triangular(a, c, b)
    ev, seq = [], [0]

    def sch(t, k, d=None):
        seq[0] += 1
        heapq.heappush(ev, (t, seq[0], k, d))

    atm_q, atm_busy, tel_q, tel_busy = [], None, [], 0
    c = dict(arrived=0, to_atm=0, to_tellers_direct=0, left_after_atm=0, atm_to_tellers=0, served_atm_only=0,
             served_tellers=0, balk_atm=0, balk_tellers=0)
    tis = []; area_q = 0.0; area_busy = 0.0; last = 0.0; hourly = []; next_h = 60.0

    def acc(t):
        nonlocal area_q, area_busy, last
        area_q += len(atm_q) * (t - last); area_busy += tel_busy * (t - last); last = t

    def teller_arrive(t, born):
        nonlocal tel_busy
        if len(tel_q) >= tel_cap:
            c["balk_tellers"] += 1; return
        if tel_busy < n_tel:
            tel_busy += 1; sch(t + tri(3, 5, 20), "tel_done", born)
        else:
            tel_q.append(born)

    sch(rng.exponential(1 / lam), "arr")
    while True:
        t, _, k, d = heapq.heappop(ev) if ev else (T, 0, "end", None)
        while next_h <= min(t, T):
            acc(next_h)
            hourly.append(dict(time_min=next_h, **c, atm_queue_mean=area_q / next_h,
                               teller_utilization=area_busy / (n_tel * next_h),
                               time_in_system_mean_min=np.mean(tis) if tis else np.nan, time_in_system_n=len(tis)))
            next_h += 60.0
        if t >= T:
            break
        acc(t)
        if k == "arr":
            sch(t + rng.exponential(1 / lam), "arr"); c["arrived"] += 1
            if rng.random() < p_atm:
                c["to_atm"] += 1
                if len(atm_q) >= atm_cap:
                    c["balk_atm"] += 1
                elif atm_busy is None:
                    atm_busy = t; sch(t + tri(1, 2, 4), "atm_done", t)
                else:
                    atm_q.append(t)
            else:
                c["to_tellers_direct"] += 1; teller_arrive(t, t)
        elif k == "atm_done":
            born = d
            if atm_q:
                nb = atm_q.pop(0); sch(t + tri(1, 2, 4), "atm_done", nb); atm_busy = nb
            else:
                atm_busy = None
            if rng.random() < p_leave:
                c["left_after_atm"] += 1; c["served_atm_only"] += 1; tis.append(t - born)
            else:
                c["atm_to_tellers"] += 1; teller_arrive(t, born)
        elif k == "tel_done":
            c["served_tellers"] += 1; tis.append(t - d)
            if tel_q:
                nb = tel_q.pop(0); sch(t + tri(3, 5, 20), "tel_done", nb)
            else:
                tel_busy -= 1
    return pd.DataFrame(hourly), np.array(tis)


def figure(H, T, path):
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400,
                         "savefig.bbox": "tight", "axes.titlesize": 9, "axes.titlelocation": "left",
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 8})
    BLUE, ORANGE, GREY = "#1f5fa8", "#d9822b", "#9a9a9a"
    g = H.groupby("time_min"); h = g.time_min.first() / 60
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw=dict(wspace=0.45))
    lo, hi = g.teller_utilization.min(), g.teller_utilization.max()
    ax[0].fill_between(h, lo, hi, color=BLUE, alpha=0.2, lw=0)
    ax[0].plot(h, g.teller_utilization.mean(), color=BLUE, lw=1.5)
    ax[0].set(xlabel="Model time (h)", ylabel="Teller utilization", ylim=(lo.min() - 0.01, 1.005),
              title="Tellers saturate within hours")
    ax[1].plot(h, g.balk_tellers.mean(), color=ORANGE, lw=1.5); ax[1].plot(h, g.balk_atm.mean(), color=BLUE, lw=1.5)
    ax[1].text(h.iloc[-1], g.balk_tellers.mean().iloc[-1], " teller\n queue", color=ORANGE, va="center", fontsize=7)
    ax[1].text(h.iloc[-1], g.balk_atm.mean().iloc[-1] + 4, " ATM\n queue", color=BLUE, va="bottom", fontsize=7)
    ax[1].set(xlabel="Model time (h)", ylabel="Customers turned away", title="Balking is mostly at tellers",
              xlim=(0, h.iloc[-1] * 1.25))
    ax[2].hist(T, bins=np.arange(0, T.max() + 2, 2), weights=np.full(len(T), 1 / len(T)), color=GREY)
    ax[2].set(xlabel="Time in system (min)", ylabel="Share of served customers", title="Long tail from teller waits")
    for a, l in zip(ax, "abc"):
        a.text(-0.18, 1.02, l, transform=a.transAxes, fontweight="bold", fontsize=10, va="bottom")
    fig.savefig(path); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--hours", type=float, default=24)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    H, TIS = [], []
    for seed in range(1, a.reps + 1):
        h, tis = bank(seed, T=a.hours * 60)
        h.insert(0, "replication", seed); H.append(h)
        TIS.append(pd.DataFrame(dict(replication=seed, time_in_system_min=tis)))
    H = pd.concat(H); T = pd.concat(TIS)
    H.to_csv(OUT / "des_reference_hourly_runs.csv", index=False)
    T.to_csv(OUT / "des_reference_time_in_system_samples.csv", index=False)
    hs = H.groupby("time_min").agg(["mean", "std"]); hs.columns = [f"{x}_{y}" for x, y in hs.columns]
    hs.reset_index().to_csv(OUT / "des_reference_hourly_summary.csv", index=False)
    figure(H, T.time_in_system_min.to_numpy(), OUT / "bank_reference_figure.png")
    print(hs.loc[[hs.index.max()], ["balk_atm_mean", "balk_tellers_mean", "atm_queue_mean_mean",
                                    "teller_utilization_mean", "time_in_system_mean_min_mean"]].round(3).to_string())


if __name__ == "__main__":
    main()
