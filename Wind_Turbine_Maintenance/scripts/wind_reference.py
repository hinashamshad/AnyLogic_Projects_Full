"""Python references for Wind_Turbine_Maintenance (NOT AnyLogic runs).

1. The lab guide's own program (data/source/参考结果复现程序.py), imported unchanged; its
   simulate() is called for each fleet and seed 1..20.
2. A copy of that program changed to this model's request tracking (lines marked CHANGE):
   - a completed job clears only the request it belongs to (a truck cannot end a Failure);
   - after an emergency repair a turbine with an open scheduled request returns to ScheduledService;
   - a scheduled cycle that comes due while the previous scheduled request is open is skipped;
   - a vehicle is reserved the moment it is dispatched.

Writes to ../results/reference/: *_runs.csv (one row per run), *_summary.csv, wind_reference_figure.png

Usage: python wind_reference.py [--guide PATH] [--seeds 20]
"""
import argparse, heapq, importlib.util, math
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "reference"
GUIDE = ROOT / "data" / "source" / "参考结果复现程序.py"
FLEETS = ((1, 5), (2, 5), (3, 5), (2, 1))


def simulate_tracked(n_heli=2, n_truck=5, n_turb=10, T=8760.0, seed=1, MTTF=250.0, svc_timeout=336.0,
                     v_truck=500.0, v_heli=2000.0, center=(500.0, 300.0)):
    rng = np.random.default_rng(seed)
    pos = [(rng.uniform(0, 1000), rng.uniform(0, 600)) for _ in range(n_turb)]
    ev, seq = [], [0]

    def sched(t, kind, data):
        seq[0] += 1; heapq.heappush(ev, (t, seq[0], kind, data))

    state = ["Operating"] * n_turb; tok = [0] * n_turb; entry = [0.0] * n_turb
    tin = {s: [0.0] * n_turb for s in ("Operating", "Failure", "ScheduledService")}
    fail_start = [None] * n_turb; resp = []
    act_auto = [None] * n_turb; act_avia = [None] * n_turb          # CHANGE: open request per type
    nfail = [0]; nsched = [0]; skipped = [0]
    trans = [{"type": "AVIA", "v": v_heli, "state": "AtCenter", "req": None} for _ in range(n_heli)] + \
            [{"type": "AUTO", "v": v_truck, "state": "AtCenter", "req": None} for _ in range(n_truck)]
    queues = {"AUTO": [], "AVIA": []}; busy = [0.0] * len(trans); rid = [0]
    dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])

    def set_state(i, s, t):
        tin[state[i]][i] += t - entry[i]; state[i] = s; entry[i] = t; tok[i] += 1
        if s == "Operating":
            sched(t + rng.exponential(MTTF), "fail", (i, tok[i]))
        elif s == "Failure":
            fail_start[i] = t; nfail[0] += 1; send_request(i, "AVIA", t)
        else:
            sched(t + rng.exponential(168.0), "sfail", (i, tok[i]))   # CHANGE: request sent by the transition

    def send_transport(k, req, t):
        tr = trans[k]; tr["state"] = "MovingToTurbine"; tr["req"] = req; tr["start"] = t
        sched(t + dist(center, pos[req[0]]) / tr["v"], "arrive_turb", k)

    def send_request(i, typ, t):
        rid[0] += 1; req = (i, typ, rid[0])
        if typ == "AUTO":
            act_auto[i] = req
        else:
            act_avia[i] = req
        k = next((k for k, tr in enumerate(trans)
                  if tr["type"] == typ and tr["state"] == "AtCenter" and tr["req"] is None), None)
        if k is not None:
            send_transport(k, req, t)
        else:
            queues[typ].append(req)

    for i in range(n_turb):
        sched(rng.exponential(MTTF), "fail", (i, 0)); sched(1 + i * 24.0, "scheduled", i)
    while ev:
        t, _, kind, d = heapq.heappop(ev)
        if t > T:
            break
        if kind == "fail":
            i, k = d
            if k == tok[i] and state[i] == "Operating":
                set_state(i, "Failure", t)
        elif kind == "sfail":
            i, k = d
            if k == tok[i] and state[i] == "ScheduledService":
                set_state(i, "Failure", t)
        elif kind == "scheduled":
            sched(t + svc_timeout, "scheduled", d)
            if act_auto[d] is not None:
                skipped[0] += 1                                           # CHANGE
            elif state[d] == "Operating":
                nsched[0] += 1; set_state(d, "ScheduledService", t); send_request(d, "AUTO", t)
        elif kind == "arrive_turb":
            tr = trans[d]; tr["state"] = "Servicing"
            sched(t + (rng.uniform(10, 20) if tr["type"] == "AVIA" else 10.0), "svc_done", d)
        elif kind == "svc_done":
            tr = trans[d]; req = tr["req"]; i = req[0]; tr["req"] = None; tr["state"] = "MovingToMC"
            if req[1] == "AVIA" and act_avia[i] is req:                    # CHANGE: clears only its own request
                act_avia[i] = None
                if state[i] == "Failure":
                    resp.append(t - fail_start[i])
                    set_state(i, "ScheduledService" if act_auto[i] is not None else "Operating", t)
            elif req[1] == "AUTO" and act_auto[i] is req:
                act_auto[i] = None
                if state[i] == "ScheduledService":
                    set_state(i, "Operating", t)
            sched(t + dist(pos[i], center) / tr["v"], "arrive_mc", d)
        elif kind == "arrive_mc":
            tr = trans[d]; busy[d] += t - tr["start"]; tr["state"] = "AtCenter"
            if queues[tr["type"]]:
                send_transport(d, queues[tr["type"]].pop(0), t)
    for i in range(n_turb):
        tin[state[i]][i] += T - entry[i]
    for k, tr in enumerate(trans):
        if tr["state"] != "AtCenter":
            busy[k] += T - tr["start"]
    return dict(resp=np.mean(resp) if resp else float("nan"), n_repairs=len(resp), fail=sum(tin["Failure"]) / (T * n_turb),
                heli=np.mean(busy[:n_heli]) / T, truck=np.mean(busy[n_heli:]) / T, failures=nfail[0],
                scheduled=nsched[0], skipped=skipped[0])


def summarise(df, cols):
    s = df.groupby(["helicopters", "trucks"])[cols].agg(["mean", "std", "count"])
    s.columns = [f"{a}_{b}" for a, b in s.columns]
    return s.reset_index()


def figure(G, M, path):
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400,
                         "savefig.bbox": "tight", "axes.titlesize": 9, "axes.titlelocation": "left",
                         "xtick.labelsize": 7, "ytick.labelsize": 7})
    BLUE, GREY = "#1f5fa8", "#9a9a9a"
    G, M = G[G.trucks == 5], M[M.trucks == 5]
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6), gridspec_kw=dict(wspace=0.35))
    rng = np.random.default_rng(0)
    for a, col, yl, ttl in ((ax[0], "mean_failure_to_repair_h", "Failure-to-repair time (h)", "A second helicopter helps most"),
                            (ax[1], "helicopter_utilization", "Helicopter utilization", "Utilization falls with fleet size")):
        for df, off, c in ((G, -0.15, GREY), (M, 0.15, BLUE)):
            for nh, grp in df.groupby("helicopters"):
                a.scatter(nh + off + rng.uniform(-0.05, 0.05, len(grp)), grp[col], s=8, color=c, alpha=0.7, lw=0)
                a.plot([nh + off - 0.09, nh + off + 0.09], [grp[col].median()] * 2, color="black", lw=1.5)
        a.set(xticks=[1, 2, 3], xlabel="Helicopters (5 trucks)", ylabel=yl, title=ttl); a.margins(0.06)
    ax[0].text(0.97, 0.95, "guide's program", transform=ax[0].transAxes, fontsize=7, color=GREY, ha="right", va="top")
    ax[0].text(0.97, 0.85, "tracked requests", transform=ax[0].transAxes, fontsize=7, color=BLUE, ha="right", va="top")
    for a, l in zip(ax, "ab"):
        a.text(-0.18, 1.02, l, transform=a.transAxes, fontweight="bold", fontsize=10, va="bottom")
    fig.savefig(path); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--guide", default=str(GUIDE)); ap.add_argument("--seeds", type=int, default=20)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("guide_ref", a.guide)
    guide = importlib.util.module_from_spec(spec); spec.loader.exec_module(guide)
    g_rows, m_rows = [], []
    for nh, nt in FLEETS:
        for seed in range(1, a.seeds + 1):
            r = guide.simulate(nh, nt, seed=seed)
            g_rows.append(dict(helicopters=nh, trucks=nt, seed=seed, mean_failure_to_repair_h=r["resp"],
                               downtime_share=r["fail"], helicopter_utilization=r["heli"], truck_utilization=r["truck"]))
            r = simulate_tracked(nh, nt, seed=seed)
            m_rows.append(dict(helicopters=nh, trucks=nt, seed=seed, repairs=r["n_repairs"], mean_failure_to_repair_h=r["resp"],
                               downtime_share=r["fail"], helicopter_utilization=r["heli"], truck_utilization=r["truck"],
                               failures=r["failures"], scheduled_services=r["scheduled"], skipped_schedules=r["skipped"]))
    G, M = pd.DataFrame(g_rows), pd.DataFrame(m_rows)
    cols = ["mean_failure_to_repair_h", "downtime_share", "helicopter_utilization", "truck_utilization"]
    G.to_csv(OUT / "guide_python_reference_runs.csv", index=False)
    M.to_csv(OUT / "tracked_logic_reference_runs.csv", index=False)
    summarise(G, cols).to_csv(OUT / "guide_python_reference_summary.csv", index=False)
    ms = summarise(M, cols + ["failures"]); ms.to_csv(OUT / "tracked_logic_reference_summary.csv", index=False)
    figure(G, M, OUT / "wind_reference_figure.png")
    print(ms[["helicopters", "trucks"] + [c + "_mean" for c in cols]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
