from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "simulation" / "m8_5" / "src")]

from veritas.m2_2_primitives import equilibria_a, force_decomposition, response_a
from veritas_sim import MarketConfig, run_market
from veritas_sim.engine import analytical_distributions

st.set_page_config(page_title="VERITAS Lab", page_icon=":material/science:", layout="wide")
st.title("VERITAS Lab", icon=":material/science:")
st.caption("Agent-based computational laboratory · SIMULATED MODEL OUTCOME · no human or empirical data")

PRESETS = json.loads((HERE / "presets" / "presets.json").read_text(encoding="utf-8"))


@st.cache_data(max_entries=128, show_spinner=False)
def cached_run(config_dict: dict):
    config_dict = dict(config_dict)
    config_dict["seller_params"] = tuple(config_dict["seller_params"])
    config_dict["buyer_params"] = tuple(config_dict["buyer_params"])
    return run_market(MarketConfig(**config_dict)).to_dict()


with st.sidebar:
    st.header("Model controls", icon=":material/tune:")
    preset_name = st.selectbox("Scenario preset", list(PRESETS), key="preset")
    preset = PRESETS[preset_name]
    with st.form("controls"):
        mode = st.segmented_control("Mode", ["static", "adaptive"], default="adaptive")
        pi = st.slider("Prior high quality π", 0.05, 0.95, float(preset.get("pi", .3)), .05)
        cost = st.slider("Fabrication cost c", 0.01, 0.90, float(preset.get("cost", .41)), .01)
        capacity = st.slider("Verification capacity A", 0.05, 1.50, float(preset.get("capacity", .8)), .05)
        n_sellers = st.select_slider("Seller count", [50,100,500,1000,10000], value=1000)
        n_buyers = st.select_slider("Buyer count", [50,100,500,1000,10000], value=1000)
        seller_distribution = st.selectbox("Seller return F", ["lognormal","uniform","gamma"])
        buyer_distribution = st.selectbox("Buyer threshold G", ["beta","uniform","discrete"],
                                           index=["beta","uniform","discrete"].index(preset.get("buyer_distribution","beta")))
        technology = st.selectbox("Congestion technology", ["rational","hard","exponential"])
        strength = st.slider("Congestion strength λ", .2, 2.0, float(preset.get("strength",1.0)), .1)
        seller_behavior = st.selectbox("Seller behavior", ["rational","logit","bounded_bayesian","random"],
                                       index=["rational","logit","bounded_bayesian","random"].index(preset.get("seller_behavior","rational")))
        buyer_behavior = st.selectbox("Buyer behavior", ["rational","logit","bounded_bayesian","random"],
                                      index=["rational","logit","bounded_bayesian","random"].index(preset.get("buyer_behavior","rational")))
        seller_beta = st.slider("Seller inverse noise", 1.0, 100.0, float(preset.get("seller_beta",20.0)), 1.0)
        buyer_beta = st.slider("Buyer inverse noise", 1.0, 100.0, float(preset.get("buyer_beta",20.0)), 1.0)
        periods = st.slider("Periods", 1, 100, 20)
        seed = st.number_input("Random seed", 0, 2_000_000_000, 8501)
        initial_x = st.slider("Initial deceptive share", 0.0, 1.0, float(preset.get("initial_x",.1)), .01)
        submitted = st.form_submit_button("Run simulation", type="primary", icon=":material/play_arrow:")

seller_params = {"lognormal":(0.,.2),"uniform":(0.,2.),"gamma":(3.,.45)}[seller_distribution]
buyer_params = {"beta":(2.,5.),"uniform":(1.,1.),"discrete":(7.,1.)}[buyer_distribution]
config = MarketConfig(seed=int(seed), n_sellers=int(n_sellers), n_buyers=int(n_buyers), periods=periods,
    mode=mode or "adaptive", pi=pi, cost=cost, capacity=capacity, congestion_strength=strength,
    technology=technology, seller_distribution=seller_distribution, seller_params=seller_params,
    buyer_distribution=buyer_distribution, buyer_params=buyer_params, seller_behavior=seller_behavior,
    buyer_behavior=buyer_behavior, seller_beta=seller_beta, buyer_beta=buyer_beta, initial_x=initial_x)

output_slot = st.container()
with output_slot.skeleton():
    result = cached_run(config.to_dict())
summary = result["summary"]
periods_df = pd.DataFrame(result["periods"])


def line_figure(frame, x, ys, x_label, y_label):
    fig, ax = plt.subplots(figsize=(6.4, 3.5))
    for column in ys:
        ax.plot(frame[x], frame[column], label=column)
    ax.set_xlabel(x_label); ax.set_ylabel(y_label); ax.legend(frameon=False)
    fig.tight_layout()
    return fig

with st.container(horizontal=True):
    for label,key in (("Deceptive entry x","x"),("Survival s","s"),("Buyer demand D","D"),("Posterior μ","mu")):
        st.metric(label, f"{summary[key]:.3f}", border=True)

with st.container(horizontal=True):
    for label,key in (("Seller sensitivity E_F","E_F"),("Congestion E_C","E_C"),("Buyer discipline E_B","E_B"),
                      ("Feedback Δ","Delta"),("Verification utilization","capacity_utilization"),("Welfare","welfare")):
        st.metric(label, f"{summary[key]:.3f}", border=True)

left,right = st.columns(2)
with left:
    with st.container(border=True):
        st.subheader("Market path")
        st.pyplot(line_figure(periods_df,"period",["x","s","D","mu"],"Period","Share"))
with right:
    with st.container(border=True):
        st.subheader("Response map")
        sellers,buyers=analytical_distributions(config)
        grid=[i/100 for i in range(101)]
        response=pd.DataFrame({"x":grid,"T(x)":[response_a(x,cost,capacity,sellers,buyers,pi,strength,technology) for x in grid],"45-degree line":grid})
        st.pyplot(line_figure(response,"x",["T(x)","45-degree line"],"x","Response"))

left,right = st.columns(2)
with left:
    with st.container(border=True):
        st.subheader("Congestion versus discipline")
        forces=[force_decomposition(x,capacity,buyers,pi,strength,technology) for x in grid]
        force_df=pd.DataFrame({"x":grid,"Congestion":[f["congestion"] for f in forces],"Discipline":[f["discipline"] for f in forces]})
        st.pyplot(line_figure(force_df,"x",["Congestion","Discipline"],"x","Marginal force"))
with right:
    with st.container(border=True):
        st.subheader("Equilibrium branches")
        roots=equilibria_a(cost,capacity,sellers,buyers,pi,strength,technology,grid=2001)
        st.json(roots)

with st.container(border=True):
    st.subheader("One-click treatment experiment")
    treatment=st.selectbox("Synthetic treatment",["Lower fabrication cost","Higher verification capacity","Stronger buyer discipline"],key="treatment")
    if st.button("Run paired treatment",icon=":material/experiment:",key="paired"):
        changed={"Lower fabrication cost":replace(config,cost=max(.01,config.cost*.75)),
                 "Higher verification capacity":replace(config,capacity=config.capacity*1.25),
                 "Stronger buyer discipline":replace(config,buyer_distribution="uniform",buyer_params=(1.,1.))}[treatment]
        alt=cached_run(changed.to_dict())["summary"]
        differences=pd.DataFrame({"Outcome":["x","s","D","mu","welfare"],
          "Baseline":[summary[k] for k in ("x","s","D","mu","welfare")],
          "Treatment":[alt[k] for k in ("x","s","D","mu","welfare")]})
        differences["Synthetic difference"]=differences["Treatment"]-differences["Baseline"]
        st.warning("SIMULATED MODEL OUTCOME — paired seed difference, not empirical evidence.")
        st.json(differences.to_dict(orient="records"))

with st.container(border=True):
    st.subheader("Local exports")
    st.download_button("Configuration JSON",json.dumps(config.to_dict(),indent=2),"veritas_config.json","application/json")
    st.download_button("Simulation CSV",periods_df.to_csv(index=False),"veritas_simulation.csv","text/csv")
    st.download_button("Summary JSON",json.dumps(summary,indent=2,allow_nan=True),"veritas_summary.json","application/json")

st.caption(f"Model {result['model_version']} · run {result['run_id']} · seed {result['seed']} · SIMULATED MODEL OUTCOME")
