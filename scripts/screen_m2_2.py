"""Small, deterministic M2.2 primitive-selection screen (not a broad sweep)."""
from pathlib import Path
import csv,sys
import numpy as np
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"src"))
from veritas.m2_1_heterogeneous import LognormalReturns,GammaReturns
from veritas.m2_2_primitives import *

def main():
    sellers=[LognormalReturns(0,.2),GammaReturns(10,.15)]
    buyers=[PowerThresholds(1),IntegerBetaThresholds(2,5)]
    techs=["rational","exponential"]
    As=[.3,.8,1.2,2.0];cs=np.linspace(.15,.7,40)
    rows=[]
    for B in buyers:
      for S in sellers:
       for tech in techs:
        best=[];where=None
        for A in As:
         for c in cs:
          es=equilibria_a(float(c),A,S,B,technology=tech,grid=1001)
          if len(es)>len(best):best=es;where=(float(c),A)
        rows.append({"buyers":B.describe(),"sellers":S.describe(),"audit":tech,"max_equilibria":len(best),"example_c":where[0],"example_A":where[1],"equilibrium_x":";".join(f"{e['x']:.6g}" for e in best),"demand":";".join(f"{e['demand']:.6g}" for e in best)})
    out=ROOT/"results"/"m2_2_small_screen.csv"
    with out.open("w",newline="",encoding="utf-8") as h:
      w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

    # Genuine Model-A continuation at the verified lognormal/Beta(2,5) benchmark.
    S=LognormalReturns(0,.2);B=IntegerBetaThresholds(2,5);A=.8
    vals=np.linspace(.39,.43,220);pts=[]
    for c in vals:
      for e in equilibria_a(float(c),A,S,B,technology="rational",grid=1601):pts.append((c,e))
    fig,axes=plt.subplots(1,2,figsize=(9,3.6))
    for stable,marker,label in [(True,"o","stable"),(False,"x","unstable")]:
      z=[(c,e) for c,e in pts if e["stable"]==stable]
      axes[0].scatter([c for c,e in z],[e["x"] for c,e in z],s=7,marker=marker,color="black" if stable else ".55",label=label)
      axes[1].scatter([c for c,e in z],[e["demand"] for c,e in z],s=7,marker=marker,color="black" if stable else ".55",label=label)
    axes[0].set(xlabel="fabrication cost c",ylabel="equilibrium deception x")
    axes[1].set(xlabel="fabrication cost c",ylabel="rational buyer demand G(mu)")
    axes[0].legend();axes[1].legend();fig.suptitle("Model A: Beta(2,5) buyers, Lognormal(0,0.2) sellers, rational audit; A=0.8, pi=0.3")
    fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(ROOT/"figures"/f"figure21_m2_2_model_a_continuation.{ext}",bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {len(rows)} screening summaries; max roots={max(r['max_equilibria'] for r in rows)}")
if __name__=="__main__":main()
