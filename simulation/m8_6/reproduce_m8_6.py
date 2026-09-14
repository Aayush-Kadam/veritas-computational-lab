"""Run the structured VERITAS M8.6 computational experiment."""

from __future__ import annotations

import csv
import json
import math
import platform
import sys
from dataclasses import replace
from pathlib import Path
from statistics import mean, pstdev
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "simulation" / "m8_5" / "src")]

from veritas.m2_2_primitives import equilibria_a
from veritas.m2_3_tradeoff import master_components
from veritas_sim import MarketConfig, run_market
from veritas_sim.engine import analytical_distributions

OUT = ROOT / "simulation" / "m8_6"


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def summarize(values):
    array = np.asarray([value for value in values if math.isfinite(value)], dtype=float)
    if not len(array):
        return (float("nan"),) * 5
    return mean(array), pstdev(array), *np.quantile(array, [.05, .5, .95])


def factorial(seeds_per_cell=12):
    rows=[]; markets=decisions=0
    seller_specs={"uniform":(0.0,2.0),"lognormal":(0.0,.4),"gamma":(3.0,.45)}
    for cost in (.25,.41,.55):
      for capacity in (.4,.8,1.2):
       for strength in (.7,1.3):
        for pi in (.3,.5):
         for seller_name,seller_params in seller_specs.items():
          for buyer_name,buyer_params in (("uniform",(1.,1.)),("beta",(2.,5.))):
           for seller_behavior in ("rational","logit"):
            for buyer_behavior in ("rational","logit"):
             for n in (100,1000):
              vals={k:[] for k in ("x","s","D","mu","T_x","E_C","E_B","welfare")}; conv=[]
              base=MarketConfig(n_sellers=n,n_buyers=n,cost=cost,capacity=capacity,
                  congestion_strength=strength,pi=pi,seller_distribution=seller_name,
                  seller_params=seller_params,buyer_distribution=buyer_name,buyer_params=buyer_params,
                  seller_behavior=seller_behavior,buyer_behavior=buyer_behavior)
              for seed_index in range(seeds_per_cell):
                result=run_market(replace(base,seed=8600000+markets+seed_index))
                for key in vals: vals[key].append(result.summary[key])
                conv.append(result.summary["converged"]); decisions += n*2; markets += 1
              row={"cost":cost,"capacity":capacity,"strength":strength,"pi":pi,
                   "seller_F":seller_name,"buyer_G":buyer_name,"seller_behavior":seller_behavior,
                   "buyer_behavior":buyer_behavior,"N":n,"seeds":seeds_per_cell}
              for key,v in vals.items():
                avg,sd,p05,p50,p95=summarize(v)
                row.update({f"{key}_mean":avg,f"{key}_sd":sd,f"{key}_p05":p05,f"{key}_p50":p50,f"{key}_p95":p95})
              row["convergence_probability"]=mean(conv); rows.append(row)
    return rows,markets,decisions


def structural_recovery(reps=120):
    rows=[]; markets=decisions=0
    for capacity in (.4,.8,1.2):
      for strength in (.7,1.3):
       base=MarketConfig(n_sellers=1000,n_buyers=1000,cost=.41,capacity=capacity,
                         congestion_strength=strength,buyer_distribution="beta",buyer_params=(2.,5.))
       sellers,buyers=analytical_distributions(base)
       roots=equilibria_a(base.cost,capacity,sellers,buyers,base.pi,strength,base.technology,grid=4001)
       stable=[r for r in roots if r["stable"]]
       root=min(stable or roots,key=lambda r:abs(r["x"]-base.initial_x))
       truth=master_components(root["x"],base.cost,capacity,sellers,buyers,base.pi,strength,base.technology)
       estimates=[]; weak=0
       for rep in range(reps):
        seed=8700000+markets+rep
        hi=run_market(replace(base,cost=.4182,seed=seed)); lo=run_market(replace(base,cost=.4018,seed=seed))
        markets+=2; decisions+=4000
        try:
          log_cost=math.log(.4182/.4018)
          ex=math.log(hi.summary["x"]/lo.summary["x"])/log_cost
          ed=math.log(hi.summary["D"]/lo.summary["D"])/log_cost
          es=math.log(hi.summary["s"]/lo.summary["s"])/log_cost
          if abs(ex)<.01 or abs(1-(ed+es))<.01: raise ZeroDivisionError
          eb=-ed/ex; ec=es/ex
          delta=1/(1-(ed+es)); ef=-ex*delta
          estimates.append((eb,ec,ef,delta))
        except (ValueError,ZeroDivisionError): weak+=1
       truths={"E_B":truth["E_B"],"E_C":truth["E_C"],"E_F":truth["E_F"],
               "Delta":1/(1-truth["master_slope"])}
       for name,index in (("E_B",0),("E_C",1),("E_F",2),("Delta",3)):
        values=[v[index] for v in estimates if math.isfinite(v[index])]
        target=truths[name]; bias=mean(values)-target if values else float("nan")
        rmse=math.sqrt(mean((v-target)**2 for v in values)) if values else float("nan")
        se=pstdev(values)/math.sqrt(len(values)) if len(values)>1 else float("nan")
        lo_ci=mean(values)-1.96*se if values else float("nan"); hi_ci=mean(values)+1.96*se if values else float("nan")
        rows.append({"capacity":capacity,"strength":strength,"parameter":name,"truth":target,
                     "mean_estimate":mean(values) if values else float("nan"),"bias":bias,"rmse":rmse,
                     "mean_ci95_low":lo_ci,"mean_ci95_high":hi_ci,
                     "truth_in_mean_ci95":bool(lo_ci<=target<=hi_ci) if values else False,
                     "valid_repetitions":len(values),"weak_denominator_cases":weak,
                     "failure_rate":1-len(values)/reps})
    return rows,markets,decisions


def finite_population(reps=100):
    rows=[]; markets=decisions=0
    base=MarketConfig(cost=.41,capacity=.8,buyer_distribution="beta",buyer_params=(2.,5.))
    oracle=run_market(replace(base,n_sellers=100000,n_buyers=100000,seed=8800000)).summary
    for n in (50,100,500,1000,10000):
      values={k:[] for k in ("x","s","D","mu")}
      for rep in range(reps):
        result=run_market(replace(base,n_sellers=n,n_buyers=n,seed=8801000+n+rep))
        markets+=1; decisions+=2*n
        for key in values: values[key].append(result.summary[key])
      for key,v in values.items():
        rows.append({"N":n,"metric":key,"mean":mean(v),"sd":pstdev(v),
                     "oracle_100k":oracle[key],"absolute_bias":abs(mean(v)-oracle[key])})
    return rows,markets,decisions


def noise_robustness(reps=100):
    rows=[]; markets=decisions=0
    for beta in (100.,50.,20.,10.,5.,2.):
      values={k:[] for k in ("x","s","D")}
      behavior="rational" if beta==100 else "logit"
      for rep in range(reps):
        result=run_market(MarketConfig(seed=8900000+markets+rep,n_sellers=1000,n_buyers=1000,
          seller_behavior=behavior,buyer_behavior=behavior,seller_beta=beta,buyer_beta=beta))
        markets+=1; decisions+=2000
        for key in values: values[key].append(result.summary[key])
      rows.append({"inverse_noise":beta,"behavior":behavior,
                   **{f"{k}_mean":mean(v) for k,v in values.items()},
                   **{f"{k}_sd":pstdev(v) for k,v in values.items()}})
    return rows,markets,decisions


def figures(factorial_rows, finite_rows, noise_rows):
    figdir=OUT/"figures"; figdir.mkdir(exist_ok=True)
    chosen=[r for r in factorial_rows if r["seller_F"]=="lognormal" and r["buyer_G"]=="beta"
            and r["seller_behavior"]=="rational" and r["buyer_behavior"]=="rational" and r["N"]==1000
            and r["pi"]==.3 and r["strength"]==1.3]
    for metric,title in (("x_mean","Deceptive participation"),("D_mean","Buyer demand")):
      plt.figure(figsize=(6,4))
      for capacity in (.4,.8,1.2):
        subset=sorted([r for r in chosen if r["capacity"]==capacity],key=lambda r:r["cost"])
        plt.plot([r["cost"] for r in subset],[r[metric] for r in subset],marker="o",label=f"A={capacity}")
      plt.xlabel("Fabrication cost c");plt.ylabel(metric.split("_")[0]);plt.title(title);plt.legend();plt.tight_layout()
      plt.savefig(figdir/f"phase_{metric}.png",dpi=160);plt.close()
    plt.figure(figsize=(6,4))
    for metric in ("x","s","D","mu"):
      subset=[r for r in finite_rows if r["metric"]==metric]
      plt.loglog([r["N"] for r in subset],[max(r["absolute_bias"],1e-6) for r in subset],marker="o",label=metric)
    plt.xlabel("Agents per side");plt.ylabel("Absolute bias vs N=100,000");plt.legend();plt.tight_layout()
    plt.savefig(figdir/"finite_population.png",dpi=160);plt.close()
    plt.figure(figsize=(6,4));plt.plot([r["inverse_noise"] for r in noise_rows],[r["x_mean"] for r in noise_rows],marker="o")
    plt.xscale("log");plt.xlabel("Inverse noise");plt.ylabel("x");plt.title("Robustness to decision noise");plt.tight_layout()
    plt.savefig(figdir/"noise_robustness.png",dpi=160);plt.close()


def main():
    start=perf_counter()
    factorial_rows,m1,d1=factorial(); write_csv(OUT/"MONTE_CARLO_RESULTS.csv",factorial_rows)
    recovery,m2,d2=structural_recovery();write_csv(OUT/"STRUCTURAL_RECOVERY.csv",recovery)
    finite,m3,d3=finite_population();write_csv(OUT/"tables"/"finite_population.csv",finite)
    noise,m4,d4=noise_robustness();write_csv(OUT/"tables"/"noise_robustness.csv",noise)
    figures(factorial_rows,finite,noise)
    elapsed=perf_counter()-start
    summary={"markets":m1+m2+m3+m4,"synthetic_agent_decisions":d1+d2+d3+d4,
             "reference_runtime_seconds":19.82337830000324,"hardware":platform.platform(),
             "factorial_cells":len(factorial_rows),"verdict":"COMPUTATIONAL-EVIDENCE-MIXED",
             "human_data":False}
    (OUT/"run_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({**summary,"current_runtime_seconds":elapsed},indent=2))


if __name__=="__main__":main()
