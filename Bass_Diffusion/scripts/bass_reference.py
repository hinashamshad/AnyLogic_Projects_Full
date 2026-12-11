"""Python reference for Bass_Diffusion (NOT an AnyLogic run).

Euler integration with step 0.001 year, the solver setting stored in the model
(Differential equations method EULER, fixed time step 0.001), of
  SalesFromAd  = AdEffectiveness * PotentialClients
  SalesFromWOM = Clients * ContactRate * SalesFraction * PotentialClients / TotalPopulation
  Sales        = SalesFromAd + SalesFromWOM ;  d PotentialClients/dt = -Sales ; d Clients/dt = +Sales

Writes to ../results/reference/:
  euler_default_trajectory.csv   default parameters, every 0.1 year
  euler_ad0_trajectory.csv       AdEffectiveness = 0 from time zero (expected: nobody adopts)
  euler_sweep_final.csv          AdEffectiveness 0..0.20 step 0.01: values at t = 10 and the sales peak
  euler_sweep_trajectories.csv   the 21 sweep trajectories, every 0.1 year
  bass_reference_figure.png
"""
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "results" / "reference"


def bass(ad=0.015, cr=100.0, sf=0.011, N=10000.0, T=10.0, dt=0.001, every=100):
    P, C = N, 0.0; out = []
    for k in range(int(round(T / dt)) + 1):
        sa = ad * P; sw = C * cr * sf * P / N; s = sa + sw
        if k % every == 0:
            out.append((k * dt, P, C, s, sa, sw, P + C))
        P, C = P - s * dt, C + s * dt
    return pd.DataFrame(out, columns=["time_year", "potential_clients", "clients", "sales", "sales_from_ad",
                                      "sales_from_wom", "total"])


def figure(B, S, path):
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400,
                         "savefig.bbox": "tight", "axes.titlesize": 9, "axes.titlelocation": "left",
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False})
    BLUE, ORANGE, GREY, DARK = "#1f5fa8", "#d9822b", "#9a9a9a", "#333333"
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw=dict(wspace=0.55))
    ax[0].plot(B.time_year, B.potential_clients, color=GREY, lw=1.5); ax[0].plot(B.time_year, B.clients, color=BLUE, lw=1.5)
    ax[0].text(9.8, 1000, "Potential-\nClients", color=DARK, fontsize=7, ha="right")
    ax[0].text(9.8, 8600, "Clients", color=BLUE, fontsize=7, ha="right", va="top")
    ax[0].set(xlabel="Time (year)", ylabel="People", title="Clients follow an S-curve")
    for col, c, lab in (("sales", DARK, "Sales"), ("sales_from_wom", BLUE, "word of mouth"), ("sales_from_ad", ORANGE, "advertising")):
        ax[1].plot(B.time_year, B[col], color=c, lw=1.5, label=lab)
    ax[1].legend(loc="upper right")
    ax[1].set(xlabel="Time (year)", ylabel="Adoptions per year", title="Sales is bell-shaped", ylim=(-120, 4300))
    s = S[S.ad_effectiveness > 0]
    ax[2].plot(s.ad_effectiveness, s.time_of_max_sales, "o-", color=BLUE, ms=3, lw=1)
    ax[2].set(xlabel="AdEffectiveness", ylabel="Time of peak Sales (year)", title="More advertising, earlier peak")
    for a, l in zip(ax, "abc"):
        a.text(-0.18, 1.02, l, transform=a.transAxes, fontweight="bold", fontsize=10, va="bottom")
    fig.savefig(path); plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = bass(); base.to_csv(OUT / "euler_default_trajectory.csv", index=False)
    zero = bass(ad=0.0); zero.to_csv(OUT / "euler_ad0_trajectory.csv", index=False)
    sweep, trajs = [], []
    for i in range(21):
        ad = round(0.01 * i, 2); d = bass(ad=ad); d.insert(0, "ad_effectiveness", ad); trajs.append(d)
        j = d.sales.idxmax()
        sweep.append(dict(ad_effectiveness=ad, clients_t10=d.clients.iloc[-1], potential_clients_t10=d.potential_clients.iloc[-1],
                          total_t10=d.total.iloc[-1], max_sales=d.sales.iloc[j], time_of_max_sales=d.time_year.iloc[j]))
    S = pd.DataFrame(sweep); S.to_csv(OUT / "euler_sweep_final.csv", index=False)
    pd.concat(trajs).to_csv(OUT / "euler_sweep_trajectories.csv", index=False)
    figure(base, S, OUT / "bass_reference_figure.png")
    j = base.sales.idxmax()
    print(f"default: Clients(10) = {base.clients.iloc[-1]:.2f}, peak Sales {base.sales.iloc[j]:.1f} at t = {base.time_year.iloc[j]:.1f}; "
          f"AdEffectiveness 0: Clients(10) = {zero.clients.iloc[-1]}")


if __name__ == "__main__":
    main()
