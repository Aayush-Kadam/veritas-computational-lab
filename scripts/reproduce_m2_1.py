"""Deterministic M2.1 robustness sweep and theory figures."""
from pathlib import Path
import csv, json, sys
import numpy as np
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from veritas.m2_1_heterogeneous import *

OUT=ROOT/"results"/"m2_1_parameter_sweep.csv"
FIG=ROOT/"figures"
FIG.mkdir(exist_ok=True); OUT.parent.mkdir(exist_ok=True)
plt.rcParams.update({"figure.dpi":150,"font.size":9,"axes.spines.top":False,"axes.spines.right":False})

def save(name):
    plt.tight_layout()
    for ext in ("png","svg"): plt.savefig(FIG/f"{name}.{ext}",bbox_inches="tight")
    plt.close()

def root_rows(dist,tech,c,A,pi=.3,lam=1):
    latent=equilibria(c,A,dist,pi,lam,tech,grid=1201)
    es=bayesian_equilibria(c,A,dist,pi,lam,tech,grid=1201)
    xs=[e["x"] for e in es]; stable=[e["x"] for e in es if e["stable"]]; unstable=[e["x"] for e in es if not e["stable"]]
    return {
      "distribution":dist.name,"distribution_parameters":dist.describe(),"congestion_function":tech,
      "congestion_parameters":f"pi={pi};lambda={lam}","c":c,"A":A,"number_of_equilibria":len(es),
      "latent_number_of_equilibria":len(latent),
      "stable_equilibria":";".join(f"{x:.8g}" for x in stable),"unstable_equilibria":";".join(f"{x:.8g}" for x in unstable),
      "posterior_trust":";".join(f"{posterior(pi,x):.8g}" for x in xs),
      "trust_state":";".join(trust_state(pi,x,2,2) for x in xs),
      "welfare":";".join(f"{welfare(x,c,A,pi,lam,tech):.8g}" for x in xs),
      "MEC":";".join(f"{verification_mec(x,A,pi,lam,tech,2,0):.8g}" for x in xs),
      "stable_low_trust_equilibria":sum(e["stable"] and trust_state(pi,e["x"],2,2)=="low" for e in es),
      "fold_indicator":int(any(abs(e["slope"]-1)<.04 for e in es)),
      "hysteresis_indicator":0,
    }

def main():
    pi=.3; lam=1
    dists=[UniformReturns(.8,1.2),LognormalReturns(0,.3),GammaReturns(10,.15)]
    techs=["hard","rational","exponential"]
    cs=np.linspace(.03,1.35,67); As=np.linspace(.1,2.0,20)
    rows=[root_rows(d,t,float(c),float(A),pi,lam) for d in dists for t in techs for A in As for c in cs]
    with OUT.open("w",newline="",encoding="utf-8") as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

    # Fixed-point geometry: broad unique versus concentrated multiple.
    cases=[(LognormalReturns(0,.6),"rational",.4,.6,"figure13_m2_1_unique"),
           (LognormalReturns(0,.2),"rational",.6195,.4,"figure14_m2_1_multiple")]
    grid=np.linspace(0,1,600)
    for d,t,c,A,name in cases:
        plt.plot(grid,[response(x,c,A,d,pi,lam,t) for x in grid],color="black",label="T(x)")
        plt.plot(grid,grid,ls="--",color=".5",label="45 degree")
        plt.title(f"Latent entry map: {d.describe()}, {t}; c={c:g}, A={A:g}, pi={pi:g}")
        plt.xlabel("deceptive participation x");plt.ylabel("entry response T(x)");plt.legend();save(name)

    d=LognormalReturns(0,.2)
    for par,vals,c,A,name,xlabel in [("c",np.linspace(.45,.8,180),.62,.4,"figure15_m2_1_bifurcation_c","fabrication cost c"),
                                     ("A",np.linspace(.2,.8,180),.62,.4,"figure16_m2_1_bifurcation_A","verification capacity A")]:
        branch=continuation(vals,par,c=c,A=A,distribution=d,pi=pi,technology="rational")
        for stable,mark,label in [(True,"o","stable"),(False,"x","unstable")]:
            z=[r for r in branch if r["stable"]==stable]
            plt.scatter([r[par] for r in z],[r["x"] for r in z],s=7,marker=mark,color="black" if stable else ".55",label=label)
        plt.axhline(trust_threshold(pi,2,2),ls=":",color=".35",label="buyer trust threshold")
        fixed=f"A={A:g}" if par=="c" else f"c={c:g}"
        plt.title(f"Latent branches: Lognormal(0,0.2), rational; {fixed}, pi={pi:g}")
        plt.xlabel(xlabel);plt.ylabel("latent fixed-point x");plt.legend();save(name)

    # Trust threshold on c branches (posterior meaning of the jump).
    branch=continuation(np.linspace(.45,.8,180),"c",c=.62,A=.4,distribution=d,pi=pi,technology="rational")
    for stable,ls,label in [(True,"-","stable equilibria"),(False,"","unstable equilibria")]:
        z=[r for r in branch if r["stable"]==stable]
        plt.scatter([r["c"] for r in z],[r["posterior"] for r in z],s=7,marker="o" if stable else "x",color="black" if stable else ".55",label=label)
    plt.axhline(.5,ls=":",color=".35",label="posterior purchase threshold")
    plt.title("Latent-map credibility: Lognormal(0,0.2), rational; A=0.4, pi=0.3")
    plt.xlabel("fabrication cost c");plt.ylabel("posterior quality");plt.legend();save("figure17_m2_1_trust_threshold")

    # Multiplicity region and externality.
    sub=[r for r in rows if r["distribution"]=="lognormal" and r["congestion_function"]=="rational"]
    mult=np.array([[next(r["latent_number_of_equilibria"] for r in sub if abs(r["A"]-A)<1e-10 and abs(r["c"]-c)<1e-10) for c in cs] for A in As])
    plt.imshow(mult,origin="lower",aspect="auto",extent=[cs[0],cs[-1],As[0],As[-1]],cmap="Greys",vmin=1,vmax=3)
    plt.colorbar(label="latent-map roots");plt.xlabel("fabrication cost c");plt.ylabel("capacity A");plt.title("Maintained-purchase diagnostic: Lognormal(0,0.3), rational")
    save("figure18_m2_1_multiplicity_region")
    xs=np.linspace(0,1,300)
    plt.plot(xs,[verification_mec(x,.4,pi,1,"rational",2,0) for x in xs],color="black")
    plt.xlabel("deceptive participation x");plt.ylabel("marginal external cost");plt.title("Rational congestion; A=0.4, pi=0.3, loss=2")
    save("figure19_m2_1_mec")

    # Decentralized stable equilibria versus social optimum.
    cs2=np.linspace(.45,.8,100); eq=[]; so=[]
    for c in cs2:
        es=equilibria(float(c),.4,d,pi,1,"rational",grid=1201)
        eq.append(max((e["x"] for e in es if e["stable"]),default=np.nan))
        so.append(social_optimum(float(c),.4,pi,1,"rational",grid=2001)["x"])
    plt.plot(cs2,eq,color="black",label="high-x decentralized branch");plt.plot(cs2,so,ls="--",color=".5",label="social optimum")
    plt.xlabel("fabrication cost c");plt.ylabel("deceptive participation x");plt.legend();plt.title("Lognormal(0,0.2), rational; A=0.4")
    save("figure20_m2_1_equilibrium_social_optimum")
    print(json.dumps({"rows":len(rows),"latent_multiple":sum(r["latent_number_of_equilibria"]>1 for r in rows),"latent_three":sum(r["latent_number_of_equilibria"]>=3 for r in rows),"stable_bayesian_low_trust_equilibria":sum(r["stable_low_trust_equilibria"] for r in rows),"hysteresis":sum(r["hysteresis_indicator"] for r in rows),"figures":16}))

if __name__=="__main__":main()
