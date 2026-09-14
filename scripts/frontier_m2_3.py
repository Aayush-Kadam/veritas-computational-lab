"""Structured M2.3 multiplicity-versus-demand-loss frontier."""
from pathlib import Path
import csv,sys
import numpy as np
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"src"))
from veritas.m2_1_heterogeneous import UniformReturns,LognormalReturns,GammaReturns,audit_probability,evidence_mass
from veritas.m2_2_primitives import PowerThresholds,IntegerBetaThresholds,equilibria_a
from veritas.m2_3_tradeoff import *

def main():
    buyers=[PowerThresholds(1),IntegerBetaThresholds(1,2),IntegerBetaThresholds(2,2),IntegerBetaThresholds(2,5),IntegerBetaThresholds(3,5)]
    sellers=[UniformReturns(.5,2),LognormalReturns(0,.25),GammaReturns(8,.2)]
    techs=["hard","rational","exponential"]
    As=[.3,.8,1.5];cs=np.linspace(.1,.8,29);rows=[]
    for B in buyers:
      for S in sellers:
       for tech in techs:
        for A in As:
         for c in cs:
          es=equilibria_a(float(c),A,S,B,technology=tech,grid=801)
          stable=[e for e in es if e["stable"]]
          if len(es)<3 or len(stable)<2:continue
          lo,hi=stable[0],stable[-1]
          z=equilibrium_pair_metrics(lo["x"],hi["x"],A,B,technology=tech)
          comps=[master_components(e["x"],float(c),A,S,B,technology=tech) for e in es]
          flags=[]
          if z["D_L"]>.95 and z["D_H"]>.95:flags.append("nearly_all_buy")
          if z["D_L"]<.05 and z["D_H"]<.05:flags.append("almost_none_buy")
          if tech=="hard" and any(abs(A-evidence_mass(.3,e["x"]))<.02 for e in es):flags.append("hard_cap_kink")
          if isinstance(S,LognormalReturns) and S.sigma<.15:flags.append("seller_near_point_mass")
          rows.append({"buyers":B.describe(),"sellers":S.describe(),"audit":tech,"c":float(c),"A":A,"number_of_equilibria":len(es),
            "x_L":lo["x"],"x_H":hi["x"],**z,"E_C_middle":comps[1]["E_C"],"E_B_middle":comps[1]["E_B"],"E_F_middle":comps[1]["E_F"],
            "min_slope":min(e["slope"] for e in es),"max_slope":max(e["slope"] for e in es),
            "welfare_L":trade_welfare(lo["x"],float(c),A,B,technology=tech),"welfare_H":trade_welfare(hi["x"],float(c),A,B,technology=tech),
            "delta_W":trade_welfare(lo["x"],float(c),A,B,technology=tech)-trade_welfare(hi["x"],float(c),A,B,technology=tech),
            "plausibility_flag":";".join(flags) if flags else "none"})
    out=ROOT/"results"/"m2_3_numerical_frontier.csv"
    fields=list(rows[0]) if rows else []
    with out.open("w",newline="",encoding="utf-8") as h:
      w=csv.DictWriter(h,fieldnames=fields);w.writeheader();w.writerows(rows)
    if rows:
      ok=[r for r in rows if r["plausibility_flag"]=="none"];flag=[r for r in rows if r["plausibility_flag"]!="none"]
      for data,marker,label,color in [(ok,"o","no automatic flag","black"),(flag,"x","flagged",".55")]:
        plt.scatter([r["max_slope"] for r in data],[r["log_demand_loss"] for r in data],s=12,marker=marker,label=label,color=color)
      plt.xlabel("maximum equilibrium-map slope");plt.ylabel("log demand loss between stable equilibria")
      plt.title("M2.3 structured frontier: 5 buyer, 3 seller, 3 audit families")
      plt.legend();plt.tight_layout()
      for ext in ("png","svg"):plt.savefig(ROOT/"figures"/f"figure22_m2_3_tradeoff_frontier.{ext}",bbox_inches="tight")
      plt.close()
    print(f"frontier rows={len(rows)}; max_log_loss={max((r['log_demand_loss'] for r in rows),default=0):.6g}; unflagged={sum(r['plausibility_flag']=='none' for r in rows)}")
if __name__=="__main__":main()
