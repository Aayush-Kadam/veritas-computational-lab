"""Regenerate core tables and publication figures deterministically."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from veritas.m0_baseline import trade_threshold
from veritas.m1_verification import mixed_equilibrium
from veritas.m2_congestion import hard_cap_q, posterior, response_map, equilibria
from veritas.m3_evidence_intensity import inflation_metrics
from veritas.institutions.liability import minimum_fine
from veritas.m5_reputation import reputational_punishment
from veritas.m6_competition import audit_probability_competition
from veritas.metrics.trust_price_index import trust_price_index

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/"figures"; OUT=ROOT/"reports"/"reproduction_results.csv"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"figure.dpi":150,"font.size":9,"axes.spines.top":False,"axes.spines.right":False})

def save(name):
    plt.tight_layout()
    for ext in ("png","svg"): plt.savefig(FIG/f"{name}.{ext}",bbox_inches="tight")
    plt.close()

def main():
    cs=np.linspace(.03,.99,120); pi,g,loss,R,k,A=.3,2,2,1,.25,.14
    rows=[]
    # 1: baseline
    plt.plot(cs,[int(c>=R) for c in cs],color="black"); plt.axhline(trade_threshold(g,loss),ls="--",color=".5")
    plt.xlabel("fabrication cost c"); plt.ylabel("separation indicator"); save("figure01_baseline_threshold")
    # 2-4: M1/M2
    ys=[]; xs=[]; qs=[]; mus=[]; ws=[]
    for c in cs:
        z=mixed_equilibrium(pi,loss,R,c,k); x=z["x"] if z else 1.0; y=z["y"] if z else 0.0
        q=hard_cap_q(pi,x,A); mu=posterior(pi,x)
        ys.append(y); xs.append(x); qs.append(q); mus.append(mu)
        ws.append(pi*g-(1-pi)*x*(1-q)*loss-(1-pi)*x*c-q*(pi+(1-pi)*x)*k)
        rows.append([c,x,y,q,mu,ws[-1]])
    for vals,label,name in [(ys,"verification probability","figure02_verification"),(xs,"fake evidence rate","figure03_fakery"),(qs,"audit probability","figure04_congestion")]:
        plt.plot(cs,vals,color="black"); plt.xlabel("fabrication cost c"); plt.ylabel(label); save(name)
    # fixed point and bifurcation
    f=response_map(pi=pi,A=A,R=R,c=.34,precision=24)
    grid=np.linspace(0,1,300); plt.plot(grid,[f(x) for x in grid],color="black",label="response"); plt.plot(grid,grid,ls="--",color=".5",label="45 degree"); plt.legend(); plt.xlabel("x"); plt.ylabel("T(x)"); save("figure05_fixed_points")
    bc=np.linspace(.05,.9,120); branches=[]
    for c in bc:
        for e in equilibria(pi=pi,A=A,R=R,c=c,precision=24): branches.append((c,e["x"],e["stable"]))
    if branches:
        for st,mark in [(True,"o"),(False,"x")]:
            pts=[p for p in branches if p[2]==st]; plt.scatter([p[0] for p in pts],[p[1] for p in pts],s=8,marker=mark,color="black",label="stable" if st else "unstable")
    plt.xlabel("fabrication cost c"); plt.ylabel("fixed-point fakery x"); plt.legend(); save("figure06_bifurcation")
    plt.plot(bc,[min(equilibria(pi=pi,A=A,R=R,c=c,precision=24),key=lambda z:z["x"])["x"] for c in bc],color="black",label="low branch")
    plt.plot(bc,[max(equilibria(pi=pi,A=A,R=R,c=c,precision=24),key=lambda z:z["x"])["x"] for c in bc],ls="--",color=".4",label="high branch")
    plt.xlabel("fabrication cost c"); plt.ylabel("path-selected x"); plt.legend(); save("figure07_hysteresis")
    # M3
    vols=[inflation_metrics(pi,c)["volume"] for c in cs]; infos=[inflation_metrics(pi,c)["mutual_information"] for c in cs]
    fig,ax=plt.subplots(); ax.plot(cs,vols,color="black",label="volume"); ax2=ax.twinx(); ax2.plot(cs,infos,ls="--",color=".45",label="information"); ax.set_xlabel("fabrication cost c"); ax.set_ylabel("evidence volume"); ax2.set_ylabel("mutual information (bits)"); save("figure08_evidence_inflation")
    # institutional map: liability vs verification resource cost
    ds=np.linspace(.05,1,80); ks=np.linspace(.02,1,80); Z=np.array([[int(d*minimum_fine(R,.4,d)<kk) for kk in ks] for d in ds])
    plt.imshow(Z,origin="lower",aspect="auto",extent=[ks[0],ks[-1],ds[0],ds[-1]],cmap="Greys"); plt.xlabel("verification cost k"); plt.ylabel("enforcement d"); plt.colorbar(label="liability preferred"); save("figure09_institution_map")
    rs=np.linspace(0,1,100); plt.plot(rs,[reputational_punishment(R,.8,r) for r in rs],color="black"); plt.xlabel("identity reset r"); plt.ylabel("reputational punishment"); save("figure10_reputation")
    Ns=np.arange(1,21); plt.plot(Ns,[audit_probability_competition(pi,.5,int(n),A) for n in Ns],color="black"); plt.xlabel("seller count N"); plt.ylabel("audit probability"); save("figure11_competition")
    gammas=np.linspace(pi+.001,.99,100); plt.plot(gammas,[trust_price_index(pi,z,k,.98) for z in gammas],color="black"); plt.xlabel("confidence target gamma"); plt.ylabel("minimum expenditure V(gamma)"); save("figure12_trust_price_index")
    with OUT.open("w",newline="",encoding="utf-8") as h:
        w=csv.writer(h); w.writerow(["c","x","y","q","posterior","welfare"]); w.writerows(rows)
    print(f"wrote {len(rows)} rows and 24 figure files")

if __name__=="__main__": main()
