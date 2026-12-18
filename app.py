"""FED-QXSec public research portal: navigate evidence, not paid hardware."""
from pathlib import Path
import time
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from charts import historical_charts
from simulator import circuit_distribution

st.set_page_config(page_title="FED-QXSec Research Portal", layout="wide",
                   page_icon="🔬", initial_sidebar_state="collapsed")
st.markdown("""
<style>
.block-container {max-width: 1200px; padding-top: 2.7rem; padding-bottom: 3rem;}
h1 {letter-spacing: -0.035em; font-weight: 750;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius: 16px;}
[data-testid="stButton"] button {border-radius: 10px; font-weight: 600;}
[class*="st-key-pulse_stage_"] button {
  animation: fedPulse 1.4s ease-in-out infinite;
  box-shadow: 0 0 0 3px rgba(37,99,235,.2);
}
@keyframes fedPulse {0%,100% {box-shadow:0 0 0 1px rgba(37,99,235,.2);} 50% {box-shadow:0 0 0 6px rgba(37,99,235,.28);}}
@media (prefers-reduced-motion: reduce) {[class*="st-key-pulse_stage_"] button {animation:none;}}
.st-key-fed_wireboard {
  background-color:#fff;
  background-image:radial-gradient(#e5eaf3 1px,transparent 1px);
  background-size:16px 16px; border:1px solid #dbe3ef;
  padding:16px 16px 12px; border-radius:16px;
}
.st-key-fed_wireboard [data-testid="stHorizontalBlock"] {gap: .25rem;}
.st-key-fed_wireboard [data-testid="stVerticalBlock"] {gap:.25rem;}
.fed-lane {font-size:.73rem; font-weight:650; color:#53647f; text-transform:uppercase; letter-spacing:.04em; margin:4px 0;}
.fed-legend {display:flex;gap:1.1rem;flex-wrap:wrap;color:#53647f;font-size:.8rem;align-items:center;margin:0 0 .5rem;}
.fed-legend span {display:inline-flex;align-items:center;gap:.35rem;}
.fed-dot {display:inline-block;width:10px;height:10px;border-radius:50%;background:#a9b5c7;}
.fed-dot.live {background:#2563eb;}
.fed-dot.reviewed {background:#10957c;}
[class*="st-key-fed_gate_"] {--gate:#4358c8;}
[class*="st-key-fed_gate_1_"],[class*="st-key-fed_gate_2_"],[class*="st-key-fed_gate_3_"],[class*="st-key-fed_gate_4_"] {--gate:#027c87;}
[class*="st-key-fed_gate_6_"] {--gate:#7856c5;}
[class*="st-key-fed_gate_8_"],[class*="st-key-fed_gate_9_"],[class*="st-key-fed_gate_10_"],[class*="st-key-fed_gate_11_"],[class*="st-key-fed_gate_12_"] {--gate:#a15b13;}
[class*="st-key-fed_gate_13_"] {--gate:#156b55;}
[class*="st-key-fed_gate_"] button {
  min-height:76px;border-radius:11px;border:1px solid #d4deec;border-top:4px solid var(--gate);
  background:#fff;color:#182b4d;font-weight:650;font-size:.9rem;
  padding:.5rem .35rem;white-space:normal;box-shadow:0 2px 6px #172b4d0b;
}
[class*="st-key-fed_gate_"] button:hover {border-color:var(--gate);color:var(--gate);background:#f8faff;}
[class*="st-key-fed_gate_"][class*="_selected"] button {outline:2px solid var(--gate);outline-offset:1px;}
[class*="st-key-fed_gate_"][class*="_reviewed"] button {background:#edf9f5;border-color:#86cabc;border-top-color:#10957c;}
[class*="st-key-fed_gate_"][class*="_live"] button {
  background:#2563eb !important;color:#fff !important;border-color:#2563eb !important;
  animation:fedGatePulse 1.25s ease-in-out infinite;
}
@keyframes fedGatePulse {0%,100%{box-shadow:0 0 0 2px #2563eb30;}50%{box-shadow:0 0 0 7px #2563eb50;}}
.fed-gate-status {font-size:.72rem;font-weight:650;text-align:center;color:#73839a;white-space:nowrap;}
.fed-gate-status.live {color:#2563eb;}
.fed-gate-status.reviewed {color:#087d69;}
.fed-gate-scope {font-size:.68rem;color:#62748b;text-align:center;min-height:1.65rem;line-height:1.25;}
.fed-wire {position:relative;height:76px;--wire:#b1bdd0;--edge:#b1bdd0;overflow:visible;}
.fed-wire.reviewed {--wire:#10957c;--edge:#10957c;}
.fed-wire.live {--wire:#2563eb;--edge:#2563eb;}
.fed-wire.right:before,.fed-wire.left:before {content:"";position:absolute;top:37px;left:-4px;right:-4px;height:2px;background:var(--wire);}
.fed-wire.right:after,.fed-wire.left:after {content:"";position:absolute;top:33px;width:8px;height:8px;border-top:2px solid var(--edge);border-right:2px solid var(--edge);}
.fed-wire.right:after {right:-2px;transform:rotate(45deg);}
.fed-wire.left:after {left:-2px;transform:rotate(-135deg);}
.fed-wire.down {height:29px;}
.fed-wire.down:before {content:"";position:absolute;top:-4px;bottom:0;left:50%;width:2px;background:var(--wire);}
.fed-wire.down:after {content:"";position:absolute;bottom:1px;left:calc(50% - 3px);width:8px;height:8px;border-right:2px solid var(--edge);border-bottom:2px solid var(--edge);transform:rotate(45deg);}
.fed-wire.live span {position:absolute;width:7px;height:7px;border-radius:50%;background:#2563eb;box-shadow:0 0 6px #2563eb;z-index:1;}
.fed-wire.right.live span {top:34px;animation:fedFlowRight .65s linear infinite;}
.fed-wire.left.live span {top:34px;animation:fedFlowLeft .65s linear infinite;}
.fed-wire.down.live span {left:calc(50% - 2px);animation:fedFlowDown .65s linear infinite;}
@keyframes fedFlowRight {from{left:-3px}to{left:100%}}
@keyframes fedFlowLeft {from{left:100%}to{left:-3px}}
@keyframes fedFlowDown {from{top:0}to{top:95%}}
.fed-board-hint {font-size:.76rem;line-height:1.4;color:#53647f;padding:.6rem 0;}
@media (prefers-reduced-motion:reduce) {
  [class*="st-key-fed_gate_"] button,.fed-wire.live span {animation:none;}
}
@media (max-width:700px) {
  .st-key-fed_wireboard {padding:9px;}
  .fed-wire {display:none;}
  .fed-gate-status,.fed-gate-scope {white-space:normal;}
}
</style>
""", unsafe_allow_html=True)

ROOT = Path(__file__).resolve().parent
REQUIRED = ("paired_comparison", "ideal_metrics", "noise_metrics", "hardware_readiness",
    "supervised_split_counts", "federated_round_validation", "explanation_fidelity",
    "inference_latency", "training_cost", "response", "stateful_recovery_proxy",
    "clients", "shapley", "communication", "rca_summary", "twin",
    "qaoa_scale_validation", "qaoa_constrained_validation", "occlusion", "rca_lag")

@st.cache_data
def load():
    return {p.stem: pd.read_csv(p) for p in (ROOT / "data").glob("*.csv")}

data = load()
missing = sorted(set(REQUIRED) - data.keys())
if missing:
    st.error("Some experimental CSV files are missing. Upload the original data folder beside app.py, then reboot the app.")
    st.code("\n".join("data/" + name + ".csv" for name in missing))
    st.stop()

PAGES = [
    ("Research overview", "▤", "Objectives, architecture and methodology"),
    ("Datasets", "▱", "DataSense and TON IoT"),
    ("Results explorer", "↗", "Interactive classical–quantum comparisons"),
    ("Quantum simulator", "⚛", "Explore angle encoding and finite-shot measurement"),
    ("Hardware validation", "◈", "Haiqu and AWS Braket experimental evidence"),
    ("Reproducibility", "⌘", "Code, notebooks and documentation"),
]
if "portal_page" not in st.session_state:
    st.session_state.portal_page = "Home"

def navigate(page):
    st.session_state.portal_page = page
    if page!="Home" and "pipe_active" in st.session_state:
        st.session_state.pipe_active=False

def show(fig, key):
    fig.update_layout(template="plotly_white", paper_bgcolor="white", plot_bgcolor="white",
                      font=dict(color="#172b4d", family="Arial"), margin=dict(t=70,l=45,r=30,b=45))
    st.plotly_chart(fig, use_container_width=True, theme=None,
                    config={"displaylogo":False,"responsive":True,"toImageButtonOptions":{"format":"png","scale":3}}, key=key)

@st.cache_data
def all_historical():
    return historical_charts(data)

def history(start, end):
    for name, fig in all_historical():
        if start <= int(name[:2]) <= end:
            show(fig, name)

def select_dataset(key):
    return st.selectbox("Dataset", ["Both","DataSense","TON IoT"], key=key)

def filter_ds(table, dataset):
    t = data[table]
    return t if dataset == "Both" else t[t.dataset == dataset]


# Pipeline is an evidence replay: no model training, device submission, or raw-data access.
# Each stage maps to a previously calculated aggregate table, with its original evidence scope.
STAGES = [
    ("IIoT dataset","Implemented","DataSense logs/network and TON IoT processed network traffic. Physical telemetry is absent from the TON IoT experiments.","supervised_split_counts"),
    ("Data preprocessing","Implemented","Historical chronological partitions, training-only scaling/imputation and temporal features. Counts describe the saved splits, not a new preprocessing run.","supervised_split_counts"),
    ("Sensor fusion","Partial","DataSense log-derived and network feature fusion. TON IoT is network-only. Feature attribution is indirect evidence, not an independent physical sensor-fusion validation.","shapley"),
    ("Dynamic graph construction","Implemented","Time-bucketed directed device graphs in historical experiments. Window counts are supporting evidence; no device-level topology or live network is exposed here.","supervised_split_counts"),
    ("Graph neural network (GNN)","Implemented","Classical graph-based detection; selected central GNN results on held-out test partitions.","ideal_metrics"),
    ("Quantum machine learning (QML)","Simulated","Hybrid graph models with angle encoding and variational circuits. Matched classical/quantum held-out F1; no hardware measurements.","paired_comparison"),
    ("Federated learning (FL)","Simulated","IID/non-IID simulated clients, FedAvg, FedProx and trust-based aggregation. Not a live distributed deployment.","federated_round_validation"),
    ("Explainable AI (XAI)","Partial","Approximate permutation Shapley values, feature/edge occlusion and fidelity comparisons. Formal GNNExplainer and SHAP library validation are not implemented; classical and quantum explanations use different FL settings.","shapley"),
    ("Root cause analysis (RCA)","Prototype","Heuristic likely alert origins and temporal propagation candidates, not validated causal ground truth.","rca_summary"),
    ("Digital twin (DT)","Prototype","Offline replay of network windows with trust and simulated action scores, not a synchronised operational digital twin.","twin"),
    ("Quantum optimisation (QAOA)","Simulated","Simulated mitigation optimisation against exact and greedy costs. No hardware QAOA results.","qaoa_scale_validation"),
    ("Autonomous self-healing","Prototype","Simulated mitigation and recovery proxy under assumed intervention efficacy. No actual remediation or live incident recovery.","stateful_recovery_proxy"),
    ("Performance evaluation","Implemented / QPU pending","Matched five-seed detection metrics, generic simulator noise and readiness checks. Physical hardware validation remains pending.","paired_comparison"),
]
REPLAY_SECONDS = 1.6

def stage_evidence(i, dataset="Both"):
    """Return the stage's safe, aggregate evidence with the correct scope."""
    t = filter_ds(STAGES[i-1][3],dataset).copy()
    if i in (1,2,4): t=t[t.distribution.isna()].copy()
    if i==5: t=t[(t.tag=="central_gnn")&(t.partition=="test")&(t.policy=="research_f1")]
    if i in (6,13): t=t[t.policy=="research_f1"].copy()
    return t

def replay_init():
    defaults={"pipe_active":False,"pipe_step":0,"pipe_selected":1,"pipe_next":0.0,
              "pipe_log":[],"pipe_dataset":"Both"}
    for key,value in defaults.items():
        if key not in st.session_state: st.session_state[key]=value

def replay_tick(now):
    """Advance one stage only when its clock interval has elapsed."""
    s=st.session_state
    if not s.pipe_active or now < s.pipe_next: return False
    i=s.pipe_step
    t=stage_evidence(i,s.pipe_dataset)
    s.pipe_log=[*s.pipe_log,{"stage":i,"technology":STAGES[i-1][0],
        "evidence_table":STAGES[i-1][3]+".csv","records_reviewed":len(t),
        "scope":STAGES[i-1][1]}]
    if i==len(STAGES):
        s.pipe_active=False
        return True
    s.pipe_step=i+1
    s.pipe_next=now+REPLAY_SECONDS
    return False

def start_resume():
    s=st.session_state
    if s.pipe_step==0 or len(s.pipe_log)==len(STAGES):
        s.pipe_step=1;s.pipe_log=[]
    s.pipe_active=True;s.pipe_next=time.monotonic()+REPLAY_SECONDS

def pause_replay():
    st.session_state.pipe_active=False

def reset_replay():
    st.session_state.pipe_active=False;st.session_state.pipe_step=0
    st.session_state.pipe_log=[];st.session_state.pipe_next=0.0
    st.session_state.pipe_selected=1

def open_stage(i):
    st.session_state.pipe_selected=i

# Visual workflow: four lanes, sequential serpentine routing. Native buttons remain
# accessible and feed the same evidence selection state as the earlier dashboard.
GATE_SYMBOLS = ["▤","≋","⊕","◇","▦","⚛","⇄","◎","⌖","◈","∿","⟳","▥"]
GATE_LABELS = ["IIoT Dataset","Preprocessing","Sensor Fusion","Dynamic Graph",
    "GNN","QML","Federated Learning","XAI","Root Cause Analysis","Digital Twin",
    "QAOA","Self-Healing","Evaluation"]
GATE_COLORS = ["#027C87"]*4+["#4358C8","#7856C5","#4358C8"]+["#A15B13"]*5+["#156B55"]
BOARD_ROWS = [(1,2,3,4),(8,7,6,5),(9,10,11,12)]
BOARD_WEIGHTS = [1,.18,1,.18,1,.18,1]

def edge_state(source,target):
    s=st.session_state
    if s.pipe_active and target==s.pipe_step: return "live"
    if target<=len(s.pipe_log): return "reviewed"
    return "waiting"

def wire(source,target,direction):
    state=edge_state(source,target)
    # All CSS class names and direction values are fixed by the local board layout.
    st.markdown(f'<div class="fed-wire {direction} {state}" aria-hidden="true"><span></span></div>',
                unsafe_allow_html=True)

def gate(i):
    s=st.session_state
    active=s.pipe_active and i==s.pipe_step
    complete=i<=len(s.pipe_log)
    selected=s.pipe_selected==i
    kind="live" if active else "reviewed" if complete else "waiting"
    scope=STAGES[i-1][1]
    with st.container(key=f"fed_gate_{i}_{kind}_{'selected' if selected else 'plain'}"):
        # Keep visible text and status on native controls; color alone is never the state indicator.
        if st.button(f"{i:02d}  {GATE_SYMBOLS[i-1]}  {GATE_LABELS[i-1]}",
                     key=f"pipe_node_{i}",type="primary" if active else "secondary",
                     use_container_width=True,help=STAGES[i-1][0]+" — "+scope):
            open_stage(i);st.rerun()
        status="● Replaying" if active else "✓ Reviewed" if complete else "○ Waiting"
        st.markdown(f'<div class="fed-gate-status {kind}">{status}</div>'
                    f'<div class="fed-gate-scope">{scope}{" · Selected" if selected else ""}</div>',
                    unsafe_allow_html=True)

def wired_board():
    with st.container(key="fed_wireboard"):
        st.markdown('<div class="fed-legend"><span><b class="fed-dot live"></b> Replaying</span>'
                    '<span><b class="fed-dot reviewed"></b> Evidence reviewed</span>'
                    '<span><b class="fed-dot waiting"></b> Waiting</span></div>',unsafe_allow_html=True)
        for rowno,stages in enumerate(BOARD_ROWS):
            name=("Data & graph preparation","Detection · federation · explainability","Analysis & response")[rowno]
            st.markdown(f'<div class="fed-lane">{name}</div>',unsafe_allow_html=True)
            cols=st.columns(BOARD_WEIGHTS,gap="small")
            for j,i in enumerate(stages):
                with cols[2*j]: gate(i)
                if j<3:
                    a,b=stages[j],stages[j+1]
                    with cols[2*j+1]:
                        wire(min(a,b),max(a,b),"right" if a<b else "left")
            # Turn at the outside edge of each lane, aligned to the next gate.
            turns=[(4,5,6),(8,9,0),(12,13,6)]
            a,b,col_idx=turns[rowno]
            cols=st.columns(BOARD_WEIGHTS,gap="small")
            with cols[col_idx]:wire(a,b,"down")
        cols=st.columns(BOARD_WEIGHTS,gap="small")
        with cols[0]:
            st.markdown('<div class="fed-board-hint">Select any module<br>to inspect its evidence.</div>',unsafe_allow_html=True)
        with cols[2]:
            st.markdown('<div class="fed-board-hint">Archived evidence<br>not live QPU execution.</div>',unsafe_allow_html=True)
        with cols[6]:gate(13)


def render_pipeline():
    replay_init()
    # Automatic updates are enabled only while replay is running. The result detail
    # below is outside the fragment, so its charts stay stable between timer ticks.
    @st.fragment(run_every=0.8 if st.session_state.pipe_active else None)
    def timeline():
        s=st.session_state
        if replay_tick(time.monotonic()): st.rerun()
        with st.container(border=True):
            st.markdown("#### 13-stage experimental pipeline")
            st.caption("Evidence replay · Review archived experiment summaries, not a new training or QPU run.")
            c1,c2,c3,c4=st.columns([1,1,1,2])
            with c1:
                label="Resume replay" if 0<s.pipe_step<14 and len(s.pipe_log)<13 else "▶ Run replay"
                if st.button(label,disabled=s.pipe_active,key="pipe_play",use_container_width=True):
                    start_resume();st.rerun()
            with c2:
                if st.button("Pause",disabled=not s.pipe_active,key="pipe_pause",use_container_width=True):
                    pause_replay();st.rerun()
            with c3:
                if st.button("Reset",key="pipe_reset",use_container_width=True):
                    reset_replay();st.rerun()
            with c4:
                ds=st.selectbox("Replay dataset",["Both","DataSense","TON IoT"],
                                key="pipe_dataset",disabled=s.pipe_active or (0<s.pipe_step and len(s.pipe_log)<13))
            done=len(s.pipe_log)
            if s.pipe_active:
                st.info(f"Replaying stage {s.pipe_step} of 13: {STAGES[s.pipe_step-1][0]}")
            elif done==13:
                st.success("Evidence replay complete. All 13 stages reviewed; experimental scope has not changed.")
            elif s.pipe_step:
                st.info(f"Paused at stage {s.pipe_step} of 13: {STAGES[s.pipe_step-1][0]}")
            else:
                st.caption("Ready · Click Run replay or select any stage directly.")
            st.progress(done/13,text=f"{done}/13 evidence stages reviewed")
            wired_board()
            with st.expander("Replay log",expanded=False):
                if s.pipe_log:
                    log=pd.DataFrame(s.pipe_log)
                    st.dataframe(log,use_container_width=True,hide_index=True)
                    st.download_button("Download replay log",log.to_csv(index=False),"evidence_replay_log.csv",key="pipe_log_dl")
                else: st.caption("Start replay to create an evidence-review log.")
    timeline()

def stage_detail():
    s=st.session_state
    i=s.pipe_selected; title,scope,description,table=STAGES[i-1]
    with st.container(border=True):
        st.markdown(f"### {i:02d} · {title}")
        st.caption(scope+" · Archived evidence")
        st.write(description)
        ds=st.selectbox("Evidence dataset",["Both","DataSense","TON IoT"],key="detail_ds")
        t=stage_evidence(i,ds)
        # Individual evidence graphs are safe summaries, not synthetic results.
        if t.empty:
            st.info("No records match this filter. Select another dataset.")
            return
        if i in (1,2):
            a=t.melt(id_vars=["dataset","partition"],value_vars=["attack","benign"],var_name="class",value_name="class_nodes")
            show(px.bar(a,x="partition",y="class_nodes",color="class",facet_row="dataset",barmode="stack",
                        title="Historical split class balance",height=520),"p_detail_split")
        elif i==3:
            a=t[t.dataset=="DataSense"].copy()
            if len(a):
                a["feature_type"]=np.where(a.feature.str.startswith("log_"),"Log-derived features","Other features")
                a=a.groupby(["model","feature_type"],as_index=False).mean_abs_shap.mean()
                show(px.bar(a,x="feature_type",y="mean_abs_shap",color="model",barmode="group",
                            title="DataSense approximate attribution by feature group (not fusion effectiveness)"),"p_detail_fusion")
            else: st.info("TON IoT has no physical-sensor fusion result in this experiment.")
        elif i==4:
            show(px.bar(t,x="partition",y="windows",color="dataset",barmode="group",
                        title="Time-window counts by historical partition (not live topology)"),"p_detail_graph")
        elif i==5:
            a=t.groupby(["dataset","pair"],as_index=False)[["f1","recall","precision","accuracy"]].mean()
            a=a.melt(id_vars=["dataset","pair"],var_name="metric",value_name="value")
            show(px.bar(a,x="metric",y="value",color="dataset",facet_col="pair",barmode="group",
                        title="Central GNN test metrics (seed means)",height=420),"p_detail_gnn")
        elif i in (6,13):
            a=t.melt(id_vars=["dataset","pair"],value_vars=["classical_f1","quantum_f1"],var_name="model",value_name="F1")
            a["model"]=a.model.map({"classical_f1":"Classical","quantum_f1":"Quantum"})
            show(px.bar(a,x="pair",y="F1",color="model",facet_row="dataset",barmode="group",
                         color_discrete_map={"Classical":"#2563eb","Quantum":"#7c3aed"},
                         title="Matched held-out F1 (five-seed means)",height=620 if ds=="Both" else 400),"p_detail_f1")
            if i==13:
                a=t.assign(delta_pp=100*t.delta,configuration=t.dataset+" / "+t.pair)
                show(px.bar(a,x="delta_pp",y="configuration",color="dataset",orientation="h",
                            title="Quantum minus classical F1 (percentage points)",height=max(420,len(a)*24)),"p_detail_delta")
        elif i==7:
            a=t[t.stress.astype(str).str.lower()=="false"].groupby(["dataset","tag","round"],as_index=False).val_ap.mean()
            show(px.line(a,x="round",y="val_ap",color="tag",facet_row="dataset",title="Validation average precision by federated round",height=620),"p_detail_fl")
        elif i==8:
            a=t.groupby(["dataset","model","feature"],as_index=False).mean_abs_shap.mean()
            a=a.sort_values("mean_abs_shap",ascending=False).groupby(["dataset","model"]).head(8)
            show(px.bar(a,x="mean_abs_shap",y="feature",color="model",facet_row="dataset",
                        facet_col="model",orientation="h",title="Approximate Shapley attribution (not matched models)",height=700),"p_detail_xai")
        elif i==9:
            show(px.bar(t,x="dataset",y="count",color="measure",barmode="group",title="Heuristic RCA candidates, not confirmed origins"),"p_detail_rca")
        elif i==10:
            a=t.assign(label=t.y.map({0:"Benign",1:"Attack"})).melt(id_vars=["dataset","label"],value_vars=["mean_trust","mean_score","action_rate"],var_name="measure",value_name="value")
            show(px.bar(a,x="measure",y="value",color="label",facet_row="dataset",barmode="group",title="Offline twin replay summary",height=520),"p_detail_twin")
        elif i==11:
            a=t.melt(id_vars=["dataset","size"],value_vars=["greedy_gap","optimality_gap"],var_name="method",value_name="gap")
            show(px.box(a,x="size",y="gap",color="method",facet_row="dataset",points="all",title="Simulated QAOA and greedy gaps",height=520),"p_detail_qaoa")
        elif i==12:
            a=t.groupby(["dataset","method","assumed_efficacy"],as_index=False).verified_fraction_of_attack_actions.mean()
            show(px.bar(a,x="method",y="verified_fraction_of_attack_actions",color="assumed_efficacy",facet_row="dataset",barmode="group",
                        title="Simulated recovery verification under assumed efficacy",height=520),"p_detail_recovery")
        st.caption(f"Source: {table}.csv · {len(t):,} selected aggregate records. Counts are not necessarily independent experiment replicates.")
        with st.expander("View evidence table"):
            st.dataframe(t,use_container_width=True,hide_index=True)
        st.download_button("Download stage evidence",t.to_csv(index=False),f"stage_{i:02d}_evidence.csv",key="pipe_detail_dl")

page = st.session_state.portal_page
st.title("FED-QXSec Research Portal")
st.caption("Hybrid Quantum–Classical Federated Learning for IoT Cybersecurity")
if page != "Home":
    st.button("← Research portal", on_click=navigate, args=("Home",), key="home_nav")
    st.divider()
    st.header(page)

if page == "Home":
    st.divider()
    for i in range(0,len(PAGES),2):
        cols = st.columns(2, gap="medium")
        for col, (title, icon, description) in zip(cols,PAGES[i:i+2]):
            with col:
                with st.container(border=True):
                    st.markdown(f'<span style="color:#2563eb;font-size:1.55rem;font-weight:600">{icon}</span>',unsafe_allow_html=True)
                    st.markdown(f"**{title}**")
                    st.caption(description)
                    st.button("Explore →", key="card_"+title, on_click=navigate, args=(title,), use_container_width=True)
    st.info("Simulator evidence is available. Physical quantum hardware validation has not yet been completed.")
    st.divider()
    st.header("Interactive experimental pipeline")
    render_pipeline()
    stage_detail()
    st.caption("FED-QXSec · Research companion · Historical experimental evidence")

elif page == "Research overview":
    st.write("FED-QXSec investigates whether hybrid quantum–classical graph learning can support federated IoT intrusion detection and risk-aware mitigation.")
    st.markdown("#### Experimental workflow")
    st.markdown("IIoT traffic and logs → preprocessing → windowed communication graphs → classical / hybrid quantum GNN → simulated federated training → detection and evaluation → explanatory and mitigation prototypes")
    scope=ROOT/"RESEARCH_SCOPE.md"
    if scope.exists(): st.markdown(scope.read_text(encoding="utf-8"))
    else: st.caption("The research scope document is included in the original portal package.")
    st.info("The study does not establish general quantum advantage, causal attack origins or live autonomous deployment.")

elif page == "Datasets":
    cols=st.columns(2)
    with cols[0]:
        with st.container(border=True):
            st.subheader("DataSense")
            st.write("Network measurements and log-derived feature fusion; independently validated physical-sensor fusion is not established.")
    with cols[1]:
        with st.container(border=True):
            st.subheader("TON IoT")
            st.write("Processed network traffic. The current experiments do not include its physical sensor telemetry.")
    st.markdown("#### Class balance and simulated clients")
    st.caption("Historical V4.1 train/test partitions and IID/non-IID client distributions. No raw network records are published here.")
    history(13,14)
    st.dataframe(data["supervised_split_counts"],hide_index=True,use_container_width=True)

elif page == "Results explorer":
    st.info("Historical simulator comparisons. No measured QPU performance is shown.")
    tabs=st.tabs(["Detection","Federated learning","Explainability & RCA","Twin & mitigation","Resources"])
    with tabs[0]:
        dataset=select_dataset("results_dataset")
        p=filter_ds("paired_comparison",dataset)
        policy=st.selectbox("Decision policy",p.policy.unique(),key="policy")
        p=p[p.policy==policy]
        pairs=st.multiselect("Configurations",sorted(p.pair.unique()),default=sorted(p.pair.unique()),key="pairs_"+dataset)
        p=p[p.pair.isin(pairs)]
        if p.empty:
            st.info("Select at least one configuration.")
        else:
            vals=p.melt(id_vars=["dataset","pair"],value_vars=["classical_f1","quantum_f1"],var_name="model",value_name="F1")
            vals["model"]=vals.model.map({"classical_f1":"Classical","quantum_f1":"Quantum"})
            show(px.bar(vals,x="pair",y="F1",color="model",facet_row="dataset",barmode="group",
                        color_discrete_map={"Classical":"#2563eb","Quantum":"#7c3aed"},
                        title="Full test F1 — matched five-seed comparisons",height=670 if dataset=="Both" else 420,
                        range_y=[0,1.05]),"f1")
            show(px.scatter(p,x="classical_f1",y="quantum_f1",color="dataset",hover_data=["pair","delta"],
                            title="Classical versus quantum F1"),"scatter")
            h=p.assign(delta_pp=100*p.delta,configuration=p.dataset+" / "+p.pair)
            show(px.bar(h,x="delta_pp",y="configuration",color="dataset",orientation="h",
                        title="Quantum minus classical F1 (percentage points)",height=max(430, len(h)*25)),"delta")
            n=filter_ds("noise_metrics",dataset)
            n=n[(n.partition=="test")&(n.noise=="combined")&n.pair.isin(pairs)]
            if len(n):
                agg=n.groupby(["dataset","pair","policy","scale"],as_index=False).f1.mean()
                show(px.line(agg,x="scale",y="f1",color="policy",facet_row="dataset",line_group="pair",
                             hover_data=["pair"],markers=True,title="Generic combined noise — simulated F1"),"noise")
            st.dataframe(p,use_container_width=True,hide_index=True)
            st.download_button("Download filtered comparison CSV",p.to_csv(index=False),"comparison.csv")
    with tabs[1]:
        st.caption("Historical V4.1, both datasets shown for context."); history(15,16)
    with tabs[2]:
        st.caption("Approximate attributions and heuristic temporal RCA candidates, not verified causal explanations."); history(17,21)
    with tabs[3]:
        st.caption("Offline twin replay, simulated optimisation and assumed recovery efficacy."); history(22,27)
    with tabs[4]:
        st.caption("Local classical and simulator resource measurements, not physical QPU latency."); history(28,29)

elif page == "Quantum simulator":
    st.warning("Educational synthetic circuit only. It does not run a trained FED-QXSec model, real QPU or calibrated device noise.")
    left,right=st.columns([1,2],gap="large")
    with left:
        with st.container(border=True):
            q=st.slider("Qubits",2,6,4)
            depth=st.slider("Variational layers",1,4,2)
            angle=st.slider("Input angle scale (radians)",0.0,3.14,1.0)
            noise=st.slider("Illustrative uniform noise mixture",0.0,0.5,0.05)
            shots=st.select_slider("Shots",[128,256,512,1024,2048,4096],value=1024)
            seed=st.number_input("Seed",0,10000,42)
    with right:
        p,sampled=circuit_distribution(q,depth,angle,noise,shots,int(seed))
        a=pd.DataFrame({"bitstring":[format(i,f"0{q}b") for i in range(2**q)],"Ideal":p,"Sampled":sampled})
        st.metric("Total variation distance",f"{np.abs(p-sampled).sum()/2:.4f}")
        show(px.bar(a.melt(id_vars="bitstring",var_name="distribution",value_name="probability"),
                    x="bitstring",y="probability",color="distribution",barmode="group",
                    title="Ideal and finite-shot probabilities",color_discrete_sequence=["#2563eb","#7c3aed"]),"simulation")

elif page == "Hardware validation":
    st.info("Physical hardware validation pending. The public portal never submits paid jobs or requests cloud credentials.")
    a,b,c=st.columns(3)
    a.metric("Frozen configurations",len(data["hardware_readiness"]))
    b.metric("Frozen circuits replayed offline",576)
    c.metric("Measured QPU results","Pending")
    st.markdown("#### Planned workflow")
    st.markdown("Frozen simulator circuits → Haiqu dry-run resource estimates → approved AWS Braket execution → matched raw / mitigated evaluation.")
    st.caption("Target design: aws_iqm_garnet via Haiqu and Amazon Braket; no separate IQM Resonance account. Dry-run estimates are not physical execution.")
    ds=select_dataset("hardware_dataset")
    h=filter_ds("hardware_readiness",ds)
    st.markdown("#### Historical V4.3 readiness gates")
    st.dataframe(h,use_container_width=True,hide_index=True)
    st.download_button("Download readiness CSV",h.to_csv(index=False),"hardware_readiness.csv")

elif page == "Reproducibility":
    st.markdown("#### Reproduce the evidence")
    st.markdown("1. Use the original public repository files and aggregate CSVs to reproduce the visualisations.\n2. Use the V4.4 research notebook and authorised frozen input bundle for frozen inference.\n3. For training reproduction, use the original V4.1 pipeline with the authorised datasets.\n4. Only execute hardware experiments after credits, credentials and budget have been confirmed.")
    st.markdown("#### Download aggregate evidence")
    options=sorted(data)
    selected=st.selectbox("Evidence table",options)
    st.dataframe(data[selected].head(100),use_container_width=True,hide_index=True)
    st.download_button("Download CSV",data[selected].to_csv(index=False),selected+".csv")
    if (ROOT/"RESEARCH_SCOPE.md").exists():
        st.download_button("Download research scope",(ROOT/"RESEARCH_SCOPE.md").read_bytes(),"RESEARCH_SCOPE.md")
    st.caption("Do not publish private frozen inputs, credentials, provider job IDs or unauthorised raw datasets.")
