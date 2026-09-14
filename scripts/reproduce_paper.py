"""Regenerate only the tables and figures used in the VERITAS paper."""
from pathlib import Path
import csv
import sys

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from veritas.m2_1_heterogeneous import (  # noqa: E402
    GammaReturns, LognormalReturns, UniformReturns, evidence_mass,
)
from veritas.m2_2_primitives import (  # noqa: E402
    IntegerBetaThresholds, PowerThresholds, equilibria_a, response_a,
)
from veritas.m2_3_tradeoff import (  # noqa: E402
    buyer_discipline_elasticity, congestion_elasticity,
    equilibrium_pair_metrics, master_components,
)
from veritas.paper_v02 import cost_comparative_statics  # noqa: E402

FIG = ROOT / "figures" / "paper"
RES = ROOT / "results" / "paper"


def savefig(name):
    for ext in ("pdf", "png"):
        plt.savefig(FIG / f"{name}.{ext}", bbox_inches="tight")
    plt.close()


def structured_frontier():
    buyers = [PowerThresholds(1), IntegerBetaThresholds(1, 2),
              IntegerBetaThresholds(2, 2), IntegerBetaThresholds(2, 5),
              IntegerBetaThresholds(3, 5)]
    sellers = [UniformReturns(.5, 2), LognormalReturns(0, .25), GammaReturns(8, .2)]
    rows = []
    for B in buyers:
        for S in sellers:
            for technology in ("hard", "rational", "exponential"):
                for A in (.3, .8, 1.5):
                    for c in np.linspace(.1, .8, 29):
                        es = equilibria_a(float(c), A, S, B, technology=technology, grid=801)
                        stable = [e for e in es if e["stable"]]
                        if len(es) < 3 or len(stable) < 2:
                            continue
                        lo, hi = stable[0], stable[-1]
                        z = equilibrium_pair_metrics(lo["x"], hi["x"], A, B,
                                                     technology=technology)
                        comps = [master_components(e["x"], float(c), A, S, B,
                                                   technology=technology) for e in es]
                        flags = []
                        if z["D_L"] > .95 and z["D_H"] > .95:
                            flags.append("nearly_all_buy")
                        if z["D_L"] < .05 and z["D_H"] < .05:
                            flags.append("almost_none_buy")
                        if technology == "hard" and any(
                                abs(A-evidence_mass(.3, e["x"])) < .02 for e in es):
                            flags.append("hard_cap_kink")
                        rows.append({
                            "buyers": B.describe(), "sellers": S.describe(),
                            "audit": technology, "A": A, "c": float(c),
                            "n_equilibria": len(es), "x_L": lo["x"], "x_H": hi["x"],
                            "D_L": z["D_L"], "D_H": z["D_H"],
                            "relative_demand_loss": z["relative_demand_loss"],
                            "log_demand_loss": z["log_demand_loss"],
                            "log_survival_gain": z["log_survival_gain"],
                            "bound_slack": z["bound_slack"],
                            "middle_E_C": comps[1]["E_C"],
                            "middle_E_B": comps[1]["E_B"],
                            "middle_E_F": comps[1]["E_F"],
                            "max_slope": max(e["slope"] for e in es),
                            "plausibility_flag": ";".join(flags) if flags else "none",
                        })
    with (RES / "frontier.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    return rows


def force_figure():
    B = IntegerBetaThresholds(2, 5); xs = np.linspace(.01, 1, 400)
    plt.plot(xs, [congestion_elasticity(x, .8) for x in xs], label=r"congestion $E_C$", color="black")
    plt.plot(xs, [buyer_discipline_elasticity(x, B) for x in xs], label=r"discipline $E_B$", color="0.5", linestyle="--")
    plt.xlabel("deceptive entry x"); plt.ylabel("elasticity")
    plt.title("Opposing local forces"); plt.legend(); plt.tight_layout()
    savefig("figure1_forces")


def equilibrium_figure():
    xs = np.linspace(0, 1, 600)
    cases = [
        ("Demand-discipline benchmark", .30, .8, LognormalReturns(0, .25), PowerThresholds(1), "rational"),
        ("Three-equilibrium illustration", .30, 1.5, LognormalReturns(0, .25), IntegerBetaThresholds(3, 5), "exponential"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.7), sharex=True, sharey=True)
    records = []
    for ax, (title, c, A, S, B, tech) in zip(axes, cases):
        ys = [response_a(float(x), c, A, S, B, technology=tech) for x in xs]
        es = equilibria_a(c, A, S, B, technology=tech, grid=8001)
        ax.plot(xs, ys, color="black", label="entry map")
        ax.plot(xs, xs, color="0.6", linestyle="--", label="45-degree line")
        ax.scatter([e["x"] for e in es], [e["x"] for e in es], color="black", zorder=3)
        ax.set_title(title); ax.set_xlabel("current entry x")
        for e in es:
            records.append({"case": title, "x": e["x"], "slope": e["slope"],
                            "stable": e["stable"], "demand": e["demand"]})
    axes[0].set_ylabel("next-period entry T(x)"); axes[0].legend(fontsize=8)
    fig.tight_layout(); savefig("figure2_equilibria")
    with (RES / "examples.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader(); writer.writerows(records)


def frontier_figure(rows):
    good = [r for r in rows if r["plausibility_flag"] == "none" and r["x_L"] > 1e-6]
    other = [r for r in rows if r not in good]
    plt.scatter([r["max_slope"] for r in other], [r["log_demand_loss"] for r in other],
                marker="x", s=15, color="0.65", label="boundary or flagged")
    plt.scatter([r["max_slope"] for r in good], [r["log_demand_loss"] for r in good],
                marker="o", s=28, color="black", label="unflagged, fully interior")
    plt.xlabel("maximum equilibrium-map slope")
    plt.ylabel("log demand loss between stable equilibria")
    plt.title("Multiplicity and rational-demand deterioration")
    plt.legend(); plt.tight_layout(); savefig("figure3_frontier")


def cost_shock_figure():
    """Trace the existing M2.2 smooth fold example as fabrication cost changes."""
    B=IntegerBetaThresholds(2,5);S=LognormalReturns(0,.2);A=.8
    rows=[]
    for c in np.linspace(.4065,.4155,181):
        for e in equilibria_a(float(c),A,S,B,grid=4001):
            z=cost_comparative_statics(e["x"],float(c),A,S,B)
            rows.append({"c":float(c),"x":e["x"],"demand":e["demand"],
                         "survival":1-A/(A+evidence_mass(.3,e["x"])),
                         "slope":e["slope"],"stable":e["stable"],
                         "feedback_factor":z["feedback_factor"],
                         "epsilon_xc":z["epsilon_xc"]})
    with (RES/"cost_branches.csv").open("w",newline="",encoding="utf-8") as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    fig,axes=plt.subplots(1,3,figsize=(11,3.4))
    for stable,marker,color,label in [(True,"o","black","stable"),(False,"x","0.6","unstable")]:
        z=[r for r in rows if r["stable"]==stable]
        axes[0].scatter([r["c"] for r in z],[r["x"] for r in z],s=6,marker=marker,color=color,label=label)
        axes[1].scatter([r["c"] for r in z],[r["demand"] for r in z],s=6,marker=marker,color=color)
    stable=[r for r in rows if r["stable"] and 0<r["feedback_factor"]<30]
    axes[2].scatter([r["c"] for r in stable],[r["feedback_factor"] for r in stable],s=6,color="black")
    axes[0].set_ylabel("equilibrium deception");axes[1].set_ylabel("rational demand")
    axes[2].set_ylabel("feedback factor")
    for ax in axes:ax.set_xlabel("fabrication cost c")
    axes[0].legend(fontsize=8);fig.suptitle("Cheap-evidence response and near-fold fragility")
    fig.tight_layout();savefig("figure4_cost_shock")


def main():
    FIG.mkdir(parents=True, exist_ok=True); RES.mkdir(parents=True, exist_ok=True)
    force_figure(); equilibrium_figure(); rows = structured_frontier(); frontier_figure(rows);cost_shock_figure()
    interior = [r for r in rows if r["plausibility_flag"] == "none" and r["x_L"] > 1e-6]
    print(f"paper outputs: {len(rows)} multiplicity rows; {len(interior)} unflagged fully interior")


if __name__ == "__main__":
    main()
