"""FED-QXSec public research portal: navigate evidence, not paid hardware."""
from pathlib import Path
import time
import html
import re
import plotly.graph_objects as go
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
/* Ivory, ink navy, muted petrol and antique gold: academic editorial style. */
.stApp {background:#f3f5f2;color:#163247;}
.stApp, .stMarkdown, p, h1,h2,h3,h4,h5,h6,
[data-testid="stButton"] button, [data-testid="stCaptionContainer"], [data-testid="stMetric"] {
  font-family:"Times New Roman",Times,serif !important;
}
.block-container {max-width:1540px;padding:2rem 3rem 3rem;}
h1,h2,h3 {font-weight:700;letter-spacing:0;color:#102c43;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:12px;background:#fff;}
.hero {background:linear-gradient(116deg,#132f46 0%,#174b56 74%,#225c63 100%);
  border-radius:18px;padding:32px 36px 29px;color:#f8f7ef;margin-bottom:12px;border-left:5px solid #c2995e;}
.hero h1 {color:#fffaf0;font-size:2.55rem;line-height:1.06;margin:6px 0 9px;}
.hero p {color:#e1ebe8;font-size:1.11rem;line-height:1.4;margin:0;max-width:850px;}
.hero .eyebrow {font-size:.76rem;letter-spacing:.13em;text-transform:uppercase;color:#e1c994;}
.hero.small {padding:18px 26px;}
.hero.small h1 {font-size:1.85rem;}
.portal-heading {color:#52676c;font-size:.8rem;font-weight:700;text-transform:uppercase;letter-spacing:.12em;}
[class*="st-key-home_card_"] {background:#fff;border:1px solid #dfe6df;border-radius:13px;padding:16px 18px;min-height:175px;box-shadow:0 4px 12px #18324508;}
[class*="st-key-home_card_"] button {background:#edf4f0;border:1px solid #d2e4dd;color:#1b665f;font-weight:700;}
[class*="st-key-home_card_"] button:hover {background:#1b665f;color:white;}
.st-key-workspace_cta {background:#e8f1ee;border:1px solid #c7dcd5;border-radius:13px;padding:20px;}
.st-key-stage_inspector {background:#fff;border-top:4px solid #27796f;padding:10px;}
.evidence-summary {font-size:1.01rem;border-left:3px solid #b58d53;background:#f5f1e8;color:#244451;padding:10px 13px;border-radius:4px;margin:5px 0;}
.st-key-fed_wireboard {background-color:#fff;background-image:radial-gradient(#dce4e2 1px,transparent 1px);border:1px solid #d2e0db;padding:12px;}
.fed-lane {font-size:.78rem;letter-spacing:.025em;text-transform:capitalize;color:#37605f;}
[class*="st-key-fed_gate_"] button {font-size:.89rem;line-height:1.12;min-height:70px;color:#163247;}
[class*="st-key-fed_gate_"] {--gate:#315d86;}
[class*="st-key-fed_gate_6_"] {--gate:#6950a1;}
[class*="st-key-fed_gate_"][class*="_live"] button {background:#1b665f !important;border-color:#1b665f !important;color:white !important;}
.fed-wire.live {--wire:#1b665f;--edge:#1b665f;}
.fed-wire.live span,.fed-dot.live {background:#1b665f;}
.fed-gate-status.live {color:#1b665f;}
.fed-gate-scope{font-size:.70rem;}
[data-testid="stDataFrame"] {font-family:"Times New Roman",Times,serif;}
@media(max-width:900px){.block-container{padding:1.2rem 1rem;} .hero{padding:22px;} .hero h1{font-size:2rem;}}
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
    ("Research Overview", "menu_book", "Objectives, architecture and methodology"),
    ("Datasets", "database", "DataSense and TON IoT"),
    ("Results Explorer", "query_stats", "Interactive classical–quantum comparisons"),
    ("Quantum Simulator", "science", "Explore angle encoding and finite-shot measurement"),
    ("Hardware Validation", "memory", "Haiqu and AWS Braket experimental evidence"),
    ("Reproducibility", "code", "Code, notebooks and documentation"),
]
if "portal_page" not in st.session_state:
    st.session_state.portal_page = "Home"

def navigate(page):
    st.session_state.portal_page = page
    if page!="Interactive Experimental Pipeline" and "pipe_active" in st.session_state:
        st.session_state.pipe_active=False

ACRONYMS={"f1":"F1","f2":"F2","ap":"AP","auc":"AUC","qpu":"QPU","gnn":"GNN","qml":"QML","fl":"FL","xai":"XAI","rca":"RCA","qaoa":"QAOA","iot":"IoT","iiot":"IIoT","iid":"IID","fpr":"FPR","mcc":"MCC","rmse":"RMSE","aws":"AWS","ton":"TON","shap":"SHAP","csv":"CSV","pp":"pp","id":"ID","mae":"MAE","ece":"ECE","tn":"TN","fp":"FP","fn":"FN","tp":"TP"}
def title_word(value):
    if not isinstance(value,str):return value
    return re.sub(r"\b[A-Za-z0-9]+\b",lambda m:ACRONYMS.get(m.group().lower(),m.group() if any(c.isupper() for c in m.group()[1:]) else m.group().capitalize()),value.replace("_"," "))
def display_table(frame,**kwargs):
    st.dataframe(frame.rename(columns=title_word),**kwargs)
PALETTE=["#1b665f","#785493","#bd8c4b","#426b9b","#a95150","#63866a","#866c54","#587f97"]
def show(fig,key):
    fig.update_layout(template="plotly_white",paper_bgcolor="#ffffff",plot_bgcolor="#ffffff",colorway=PALETTE,
                      font=dict(color="#183247",family="Times New Roman, Times, serif",size=14),
                      margin=dict(t=60,l=35,r=24,b=92),legend=dict(orientation="h",y=-.12,font=dict(size=11)),
                      title_font=dict(size=19,color="#163247"))
    if fig.layout.title.text:fig.update_layout(title_text=title_word(fig.layout.title.text))
    fig.for_each_xaxis(lambda ax:ax.update(title_text=title_word(ax.title.text)) if ax.title.text else None)
    fig.for_each_yaxis(lambda ax:ax.update(title_text=title_word(ax.title.text)) if ax.title.text else None)
    if fig.layout.legend.title.text:fig.update_layout(legend_title_text=title_word(fig.layout.legend.title.text))
    for annotation in fig.layout.annotations:
        if annotation.text and "=" in annotation.text:
            left,right=annotation.text.split("=",1);annotation.text=title_word(left)+": "+right
    st.plotly_chart(fig,use_container_width=True,theme=None,config={"displaylogo":False,"responsive":True,"toImageButtonOptions":{"format":"png","scale":3}},key=key)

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
    ("Federated Learning (FL)","Simulated","IID/non-IID simulated clients, FedAvg, FedProx and trust-based aggregation. Not a live distributed deployment.","federated_round_validation"),
    ("Explainable AI (XAI)","Partial","Approximate permutation Shapley values, feature/edge occlusion and fidelity comparisons. Formal GNNExplainer and SHAP library validation are not implemented; classical and quantum explanations use different FL settings.","shapley"),
    ("Root cause analysis (RCA)","Prototype","Heuristic likely alert origins and temporal propagation candidates, not validated causal ground truth.","rca_summary"),
    ("Digital twin (DT)","Prototype","Offline replay of network windows with trust and simulated action scores, not a synchronised operational digital twin.","twin"),
    ("Quantum optimisation (QAOA)","Simulated","Simulated mitigation optimisation against exact and greedy costs. No hardware QAOA results.","qaoa_scale_validation"),
    ("Autonomous self-healing","Prototype","Simulated mitigation and recovery proxy under assumed intervention efficacy. No actual remediation or live incident recovery.","stateful_recovery_proxy"),
    ("Performance evaluation","Implemented / QPU pending","Matched five-seed detection metrics, generic simulator noise and readiness checks. Physical hardware validation remains pending.","paired_comparison"),
]
REPLAY_SECONDS = 8.0

def stage_evidence(i, dataset="Both"):
    """Return the stage's safe, aggregate evidence with the correct scope."""
    t = filter_ds(STAGES[i-1][3],dataset).copy()
    if i in (1,2,4): t=t[t.distribution.isna()].copy()
    if i==5: t=t[(t.tag=="central_gnn")&(t.partition=="test")&(t.policy=="research_f1")]
    if i in (6,13): t=t[t.policy=="research_f1"].copy()
    return t

def replay_init():
    defaults={"pipe_active":False,"pipe_step":0,"pipe_selected":1,"pipe_next":0.0,
              "pipe_log":[],"pipe_dataset":"Both","pipe_speed":8}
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
    s.pipe_selected=s.pipe_step
    s.pipe_next=now+s.pipe_speed-.2
    return False

def start_resume():
    s=st.session_state
    if s.pipe_step==0 or len(s.pipe_log)==len(STAGES):
        s.pipe_step=1;s.pipe_log=[]
    s.pipe_selected=s.pipe_step
    s.pipe_active=True;s.pipe_next=time.monotonic()+s.pipe_speed-.2

def pause_replay():
    st.session_state.pipe_active=False

def reset_replay():
    st.session_state.pipe_active=False;st.session_state.pipe_step=0
    st.session_state.pipe_log=[];st.session_state.pipe_next=0.0
    st.session_state.pipe_selected=1

def open_stage(i):
    st.session_state.pipe_selected=i
    st.session_state.pipe_active=False

# Visual workflow: four lanes, sequential serpentine routing. Native buttons remain
# accessible and feed the same evidence selection state as the earlier dashboard.
GATE_SYMBOLS = ["database","filter_alt","merge_type","hub","account_tree","science","groups","visibility","manage_search","devices","tune","healing","monitoring"]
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
        if st.button(f"{i:02d} · {GATE_LABELS[i-1]}",icon=f":material/{GATE_SYMBOLS[i-1]}:",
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
            name=("Data & Graph Preparation","Detection · Federation · Explainability","Analysis & Response")[rowno]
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
    # The board and evidence inspector share one fragment so results follow the active stage.
    @st.fragment(run_every=st.session_state.pipe_speed if st.session_state.pipe_active else None)
    def timeline():
        s=st.session_state
        if replay_tick(time.monotonic()): st.rerun()
        with st.container(border=True):
            st.markdown("#### 13-Stage Experimental Pipeline")
            st.caption("Archived Evidence Replay · Select Run To Follow Each Stage And Its Output. Selecting A Module Pauses Replay.")
            c1,c2,c3,c4,c5=st.columns([1,1,1,2,1.4])
            with c1:
                label="Resume Replay" if 0<s.pipe_step<14 and len(s.pipe_log)<13 else "Run Replay"
                if st.button(label,disabled=s.pipe_active,key="pipe_play",use_container_width=True):
                    start_resume();st.rerun()
            with c2:
                if st.button("Pause",disabled=not s.pipe_active,key="pipe_pause",use_container_width=True):
                    pause_replay();st.rerun()
            with c3:
                if st.button("Reset",key="pipe_reset",use_container_width=True):
                    reset_replay();st.rerun()
            with c4:
                ds=st.selectbox("Replay Dataset",["Both","DataSense","TON IoT"],
                                key="pipe_dataset",disabled=s.pipe_active or (0<s.pipe_step and len(s.pipe_log)<13))
            with c5:
                st.selectbox("Seconds Per Stage",[5,8,15,30],key="pipe_speed",disabled=s.pipe_active or (0<s.pipe_step and len(s.pipe_log)<13))
            done=len(s.pipe_log)
            if s.pipe_active:
                st.info(f"Replaying Stage {s.pipe_step} Of 13: {title_word(STAGES[s.pipe_step-1][0])}")
            elif done==13:
                st.success("Evidence replay complete. All 13 stages reviewed; experimental scope has not changed.")
            elif s.pipe_step:
                st.info(f"Paused At Stage {s.pipe_step} Of 13: {title_word(STAGES[s.pipe_step-1][0])}")
            else:
                st.caption("Ready · Click Run replay or select any stage directly.")
            st.progress(done/13,text=f"{done}/13 evidence stages reviewed")
            board_col,detail_col=st.columns([1.08,1],gap="large")
            with board_col: wired_board()
            with detail_col: stage_detail()
            with st.expander("Replay Log",expanded=False):
                if s.pipe_log:
                    log=pd.DataFrame(s.pipe_log)
                    display_table(log,use_container_width=True,hide_index=True)
                    st.download_button("Download Replay Log",log.to_csv(index=False),"evidence_replay_log.csv",key="pipe_log_dl")
                else: st.caption("Start replay to create an evidence-review log.")
    timeline()

# Stage explanations distinguish the historical computation from the current CSV evidence replay.
GUIDE = [
("Prepared DataSense and TON IoT network records; DataSense also includes log-derived features.","Historical: collect labelled traffic and prepare dataset partitions. Replay: read saved central split counts.","Class counts and node observations in the saved partitions.","Class balance indicates the representation of benign and attack observations, not the number of unique devices."),
("Labelled observations and chronological partition boundaries.","Historical: split chronologically; fit scaling, imputation and feature engineering on training data. Replay: inspect partition composition.","Attack prevalence and observation counts by partition.","Differences in prevalence reveal distribution shifts; this chart does not independently prove absence of leakage."),
("DataSense network and log-derived features; TON IoT network traffic only.","Historical: combine available features. Replay: aggregate approximate feature attribution by source group.","Mean absolute Shapley attribution by feature group and model.","Attributions indicate model sensitivity, not the causal benefit of fusion or physical-sensor effectiveness."),
("Time-windowed device communication relationships.","Historical: build directed communication graphs with windowed node and neighbour features. Replay: inspect saved window and node counts.","Number of graph windows and node observations by partition.","These counts describe graph construction coverage, not actual topology, graph density or live device connectivity."),
("Windowed graph features and labelled training partitions.","Historical: fit a classical central GNN and evaluate held-out test data. Replay: aggregate seed-level metrics.","Accuracy, Precision, Recall and F1.","Higher is better for each of these metrics, but class imbalance and false positives must also be considered."),
("Graph embeddings and trained variational quantum circuits.","Historical: angle-encode features; apply trainable rotations and entangling gates, then classify with a hybrid head. Replay: compare saved five-seed means.","Matched Quantum and Classical F1 for each configuration.","Above the diagonal means quantum F1 is higher on that configuration; this does not establish statistical superiority or quantum advantage."),
("Simulated IID and non-IID client partitions and local model updates.","Historical: aggregate updates with FedAvg, FedProx or trust-based methods. Replay: compute mean validation AP by round for non-stress runs.","Federated validation average precision trajectories.","Higher AP indicates better validation ranking. Clients are simulated; no new communication or training occurs."),
("Saved approximate permutation Shapley attributions for historical models.","Historical: estimate feature contribution using permutation-based attribution and occlusion. Replay: rank mean absolute attributions.","Top feature importance by data and model.","Higher absolute attribution marks greater estimated influence; the models use different FL settings and are not matched. Formal GNNExplainer/SHAP-library validation is absent."),
("Historical alert scores and temporally related network events.","Historical: apply heuristics to identify alert groups and candidate propagation paths. Replay: inspect saved counts.","Counts of candidate alert groups and temporal paths.","Candidates are investigative leads, not verified causal origins. The two count types are not additive."),
("Offline network-window replay, predicted scores and trust state.","Historical: update trust and apply bounded intervention logic. Replay: compare saved class-level summaries.","Mean trust, mean attack score and intervention rate by observed class.","A lower trust score and higher action rate can indicate a response to suspected attack; there is no live digital twin."),
("Small simulated mitigation instances with costs and constraints.","Historical: compare QAOA with exact and greedy optimisation. Replay: visualize saved case-level gaps.","Distribution of QAOA and greedy optimality gaps by problem size.","Smaller gaps indicate closer proximity to the exact optimum for these cases, not a physical QPU speedup."),
("Predicted attacks, candidate interventions and assumed efficacy.","Historical: simulate recovery and verification under assumed efficacy. Replay: compare the recorded recovery and service proxies.","Verified fraction of attack actions and mean service proxy.","Higher values may indicate better simulated recovery or availability under assumptions; they do not establish real incident recovery."),
("Five-seed matched classical and quantum held-out metrics.","Historical: evaluate matched policies and simulator robustness. Replay: display F1 differences and one-sided lower bounds.","Quantum minus Classical F1 (percentage points) and conditional lower bound.","Positive gaps favour the quantum counterpart for that configuration. Lower bounds are conditional on saved seeds; aliases and shared datasets limit inference. QPU validation remains pending.")
]

def chart_labels(frame):
    return {x:title_word(x) for x in frame.columns}

@st.cache_data
def stage_visual(i,ds):
    t=stage_evidence(i,ds)
    if t.empty:return None,"No Archived Records For This Selection."
    summary=""
    if i==1:
        a=t.groupby("dataset",as_index=False)[["attack","benign"]].sum().melt(id_vars="dataset",var_name="Class",value_name="Observations")
        a["Class"]=a.Class.str.title()
        f=px.pie(a,names="Class",values="Observations",facet_col="dataset",hole=.62,color="Class",color_discrete_map={"Attack":"#b66a31","Benign":"#287b78"},title="Class Distribution Across Saved Partitions")
        summary=f"{int(t.nodes.sum()):,} node observations across the central partitions; {int(t.attack.sum()):,} attack-labelled and {int(t.benign.sum()):,} benign."
    elif i==2:
        a=t.pivot(index="dataset",columns="partition",values="prevalence")
        f=go.Figure(go.Heatmap(z=a.to_numpy()*100,x=[title_word(x) for x in a.columns],y=a.index,colorscale=[[0,"#eef4f2"],[1,"#17655e"]],text=np.round(a.to_numpy()*100,1),texttemplate="%{text:.1f}%",colorbar=dict(title="Attack %"),hovertemplate="%{y}<br>%{x}: %{z:.1f}%<extra></extra>"))
        f.update_layout(title="Attack Prevalence Across Partitions")
        summary=f"Attack prevalence ranges from {100*t.prevalence.min():.1f}% to {100*t.prevalence.max():.1f}% in the selected partitions."
    elif i==3:
        a=t[t.dataset=="DataSense"].copy()
        if a.empty:return None,"TON IoT Is Network-Only: No Physical-Sensor Fusion Result Is Available."
        a["Feature Group"]=np.where(a.feature.str.startswith("log_"),"Log-Derived","Other")
        a=a.groupby(["model","Feature Group"],as_index=False).mean_abs_shap.mean()
        f=px.bar(a,x="mean_abs_shap",y="Feature Group",color="model",orientation="h",barmode="group",labels=chart_labels(a),title="Approximate Attribution By Feature Group")
        summary="DataSense log-derived and other feature groups are shown separately. TON IoT has no physical-sensor fusion experiment."
    elif i==4:
        f=px.scatter(t,x="windows",y="nodes",size="nodes",color="dataset",symbol="partition",hover_data=["attack","benign"],labels=chart_labels(t),title="Graph Window Coverage And Node Observations")
        summary=f"{int(t.windows.sum()):,} saved window counts and {int(t.nodes.sum()):,} node observations across the selected central partitions."
    elif i==5:
        a=t.groupby(["dataset","pair"],as_index=False)[["f1","recall","precision","accuracy"]].mean()
        a=a.melt(id_vars=["dataset","pair"],var_name="Metric",value_name="Score");a["Metric"]=a.Metric.map(title_word);a["Configuration"]=a.dataset+" / "+a.pair.map(title_word)
        f=px.line_polar(a,r="Score",theta="Metric",color="Configuration",line_close=True,range_r=[0,1],title="Central GNN Held-Out Metric Profile")
        summary=f"Mean F1 across dataset/configuration groups ranges from {t.groupby(['dataset','pair']).f1.mean().min():.3f} to {t.groupby(['dataset','pair']).f1.mean().max():.3f}."
    elif i==6:
        f=px.scatter(t,x="classical_f1",y="quantum_f1",color="dataset",hover_data=["pair","delta"],labels=chart_labels(t),range_x=[0,1.02],range_y=[0,1.02],title="Matched Classical Versus Quantum F1")
        f.add_shape(type="line",x0=0,y0=0,x1=1,y1=1,line=dict(dash="dash",color="#708091"))
        summary=f"{int((t.delta>0).sum())} of {len(t)} displayed configuration records have higher quantum F1; configuration aliases are not independent trials."
    elif i==7:
        a=t[t.stress.astype(str).str.lower()=="false"].groupby(["dataset","tag","round"],as_index=False).val_ap.mean()
        f=px.line(a,x="round",y="val_ap",color="tag",facet_row="dataset",labels=chart_labels(a),title="Federated Learning: Validation AP By Round")
        summary=f"Up to round {int(a['round'].max())}; seed-mean validation AP spans {a.val_ap.min():.3f}–{a.val_ap.max():.3f} in non-stress records."
    elif i==8:
        a=t.groupby(["dataset","model","feature"],as_index=False).mean_abs_shap.mean()
        a=a.sort_values("mean_abs_shap",ascending=False).groupby(["dataset","model"]).head(5).copy()
        a["Feature"]=a.feature; a["Group"]=a.dataset+" / "+a.model
        f=px.scatter(a,x="mean_abs_shap",y="Feature",color="model",facet_row="dataset",size="mean_abs_shap",size_max=16,hover_data=["Group"],labels=chart_labels(a),title="Top Approximate Feature Attributions")
        summary=f"{t.feature.nunique()} distinct feature identifiers in the selected evidence; the chart shows the five largest mean absolute attributions per dataset/model."
    elif i==9:
        f=px.bar(t,x="count",y="measure",color="dataset",orientation="h",barmode="group",labels=chart_labels(t),title="Heuristic Root Cause Candidate Counts")
        summary="; ".join(f"{row.dataset}: {row['measure']} = {row['count']}" for _,row in t.iterrows())+"."
    elif i==10:
        a=t.copy();a["Scenario"]=a.dataset+" / "+a.y.map({0:"Benign",1:"Attack"})
        cols=["mean_trust","mean_score","action_rate"]
        f=go.Figure(go.Heatmap(z=a[cols].to_numpy(),x=[title_word(c) for c in cols],y=a.Scenario,colorscale=[[0,"#f4eee2"],[1,"#17655e"]],zmin=0,zmax=1,text=np.round(a[cols].to_numpy(),2),texttemplate="%{text:.2f}",colorbar=dict(title="Value"),hovertemplate="%{y}<br>%{x}: %{z:.3f}<extra></extra>"))
        f.update_layout(title="Offline Digital Twin State Summary")
        summary=f"{int(t.windows.sum()):,} observed validation windows; class-level action rates span {t.action_rate.min():.1%}–{t.action_rate.max():.1%}."
    elif i==11:
        a=t.melt(id_vars=["dataset","size"],value_vars=["greedy_gap","optimality_gap"],var_name="Method",value_name="Gap");a["Method"]=a.Method.map({"greedy_gap":"Greedy","optimality_gap":"QAOA"})
        f=px.box(a,x="size",y="Gap",color="Method",facet_row="dataset",points="all",labels=chart_labels(a),title="Simulated Optimisation Gap By Problem Size")
        summary=f"{len(t)} recorded optimisation cases; problem sizes {', '.join(map(str,sorted(t['size'].unique())))}. Median recorded QAOA gap: {t.optimality_gap.median():.3f}."
    elif i==12:
        a=t.groupby(["dataset","method","assumed_efficacy"],as_index=False)[["verified_fraction_of_attack_actions","mean_service_proxy"]].mean()
        f=px.scatter(a,x="mean_service_proxy",y="verified_fraction_of_attack_actions",color="method",symbol="assumed_efficacy",facet_row="dataset",labels=chart_labels(a),title="Simulated Recovery Versus Service Proxy")
        summary=f"{len(t)} recovery-proxy records; intervention efficacy assumptions: {', '.join(f'{v:.0%}' for v in sorted(t.assumed_efficacy.unique()))}."
    else:
        a=t.assign(pp=100*t.delta,lower=100*t.lower95,configuration=t.dataset+" / "+t.pair.map(title_word))
        a=a.sort_values("pp")
        f=go.Figure()
        for dataset,b in a.groupby("dataset"):
            f.add_trace(go.Scatter(x=b.pp,y=b.configuration,mode="markers",name=dataset,error_x=dict(type="data",symmetric=False,array=np.zeros(len(b)),arrayminus=(b.pp-b.lower).clip(lower=0)),hovertemplate="%{y}<br>F1 Difference: %{x:.2f} pp<extra></extra>"))
        f.add_vline(x=0,line_dash="dot",line_color="#67798a")
        f.update_layout(title="F1 Difference And One-Sided Lower Bound",xaxis_title="Quantum − Classical F1 (Percentage Points)",height=max(440,len(a)*22))
        summary=f"Observed mean F1 difference spans {100*t.delta.min():+.2f} to {100*t.delta.max():+.2f} percentage points across the selected configuration records."
    if i!=13: f.update_layout(height=420 if ds!="Both" or i in (1,2,4,6,9,10) else 510)
    return f,summary

def stage_detail():
    s=st.session_state
    i=s.pipe_selected
    title,scope,description,table=STAGES[i-1]
    ds=s.pipe_dataset
    t=stage_evidence(i,ds)
    with st.container(border=True,key="stage_inspector"):
        st.caption(f"STAGE {i:02d} / 13 · {scope.upper()} · {ds}")
        st.subheader(title_word(title))
        st.markdown("**Output**")
        st.write(GUIDE[i-1][2])
        fig,summary=stage_visual(i,ds)
        st.markdown(f'<div class="evidence-summary">{html.escape(summary)}</div>',unsafe_allow_html=True)
        if fig is not None:show(fig,"pipeline_chart_"+str(i))
        st.markdown("**Input**")
        st.write(GUIDE[i-1][0])
        st.markdown("**Process Executed**")
        st.write(GUIDE[i-1][1])
        st.markdown("**What This Output Represents**")
        st.write(GUIDE[i-1][3])
        st.caption(f"Source: {table}.csv · {len(t):,} Selected Aggregate Records.")
        with st.expander("View Evidence Table"):
            display_table(t,use_container_width=True,hide_index=True)
            st.download_button("Download Stage Evidence",t.to_csv(index=False),f"stage_{i:02d}_evidence.csv",key="pipe_detail_dl")

page = st.session_state.portal_page
if page=="Home":
    st.markdown('<div class="hero"><div class="eyebrow">Research Portal · FED-QXSec</div><h1>Federated Quantum–Classical Intelligence For Industrial IoT Security</h1><p>Explore the experimental methodology, compare classical and quantum models, and inspect the evidence from DataSense and TON IoT.</p></div>',unsafe_allow_html=True)
    with st.container(key="workspace_cta"):
        c1,c2=st.columns([2.3,1])
        with c1:
            st.subheader("Interactive Experimental Pipeline")
            st.write("Follow the 13 research stages with synchronized input, process, output and interpretation.")
        with c2:
            st.button("Open Experimental Workspace",icon=":material/account_tree:",type="primary",on_click=navigate,args=("Interactive Experimental Pipeline",),key="pipeline_open",use_container_width=True)
    st.markdown('<div class="portal-heading">Explore The Research</div>',unsafe_allow_html=True)
    for i in range(0,len(PAGES),3):
        cols=st.columns(3,gap="medium")
        for j,(col,(title,icon,description)) in enumerate(zip(cols,PAGES[i:i+3])):
            with col:
                with st.container(key=f"home_card_{i+j}"):
                    st.markdown(f":material/{icon}:  **{title}**")
                    st.caption(description)
                    st.button("Explore",icon=":material/arrow_forward:",key="card_"+title,on_click=navigate,args=(title,),use_container_width=True)
    st.caption("Historical Simulator Evidence Available · Physical Quantum Hardware Validation Pending")
else:
    st.markdown('<div class="hero small"><div class="eyebrow">FED-QXSec Research Portal</div><h1>'+html.escape(page)+'</h1></div>',unsafe_allow_html=True)
    st.button("Return To Research Portal",icon=":material/arrow_back:",on_click=navigate,args=("Home",),key="home_nav")
if page=="Interactive Experimental Pipeline":
    render_pipeline()
elif page == "Research Overview":
    st.write("FED-QXSec investigates whether hybrid quantum–classical graph learning can support federated IoT intrusion detection and risk-aware mitigation.")
    st.markdown("#### Experimental Workflow")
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
    st.markdown("#### Class Balance And Simulated Clients")
    st.caption("Historical V4.1 train/test partitions and IID/non-IID client distributions. No raw network records are published here.")
    history(13,14)
    display_table(data["supervised_split_counts"],hide_index=True,use_container_width=True)

elif page == "Results Explorer":
    st.info("Historical simulator comparisons. No measured QPU performance is shown.")
    tabs=st.tabs(["Detection","Federated Learning","Explainability & RCA","Twin & Mitigation","Resources"])
    with tabs[0]:
        dataset=select_dataset("results_dataset")
        p=filter_ds("paired_comparison",dataset)
        policy=st.selectbox("Decision Policy",p.policy.unique(),key="policy")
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
            display_table(p,use_container_width=True,hide_index=True)
            st.download_button("Download Filtered Comparison CSV",p.to_csv(index=False),"comparison.csv")
    with tabs[1]:
        st.caption("Historical V4.1, both datasets shown for context."); history(15,16)
    with tabs[2]:
        st.caption("Approximate attributions and heuristic temporal RCA candidates, not verified causal explanations."); history(17,21)
    with tabs[3]:
        st.caption("Offline twin replay, simulated optimisation and assumed recovery efficacy."); history(22,27)
    with tabs[4]:
        st.caption("Local classical and simulator resource measurements, not physical QPU latency."); history(28,29)

elif page == "Quantum Simulator":
    st.warning("Educational synthetic circuit only. It does not run a trained FED-QXSec model, real QPU or calibrated device noise.")
    left,right=st.columns([1,2],gap="large")
    with left:
        with st.container(border=True):
            q=st.slider("Qubits",2,6,4)
            depth=st.slider("Variational Layers",1,4,2)
            angle=st.slider("Input Angle Scale (radians)",0.0,3.14,1.0)
            noise=st.slider("Illustrative Uniform Noise Mixture",0.0,0.5,0.05)
            shots=st.select_slider("Shots",[128,256,512,1024,2048,4096],value=1024)
            seed=st.number_input("Seed",0,10000,42)
    with right:
        p,sampled=circuit_distribution(q,depth,angle,noise,shots,int(seed))
        a=pd.DataFrame({"bitstring":[format(i,f"0{q}b") for i in range(2**q)],"Ideal":p,"Sampled":sampled})
        st.metric("Total Variation Distance",f"{np.abs(p-sampled).sum()/2:.4f}")
        show(px.bar(a.melt(id_vars="bitstring",var_name="distribution",value_name="probability"),
                    x="bitstring",y="probability",color="distribution",barmode="group",
                    title="Ideal and finite-shot probabilities",color_discrete_sequence=["#2563eb","#7c3aed"]),"simulation")

elif page == "Hardware Validation":
    st.info("Physical hardware validation pending. The public portal never submits paid jobs or requests cloud credentials.")
    a,b,c=st.columns(3)
    a.metric("Frozen Configurations",len(data["hardware_readiness"]))
    b.metric("Frozen Circuits Replayed Offline",576)
    c.metric("Measured QPU Results","Pending")
    st.markdown("#### Planned Workflow")
    st.markdown("Frozen simulator circuits → Haiqu dry-run resource estimates → approved AWS Braket execution → matched raw / mitigated evaluation.")
    st.caption("Target design: aws_iqm_garnet via Haiqu and Amazon Braket; no separate IQM Resonance account. Dry-run estimates are not physical execution.")
    ds=select_dataset("hardware_dataset")
    h=filter_ds("hardware_readiness",ds)
    st.markdown("#### Historical V4.3 Readiness Gates")
    display_table(h,use_container_width=True,hide_index=True)
    st.download_button("Download Readiness CSV",h.to_csv(index=False),"hardware_readiness.csv")

elif page == "Reproducibility":
    st.markdown("#### Reproduce The Evidence")
    st.markdown("1. Use the original public repository files and aggregate CSVs to reproduce the visualisations.\n2. Use the V4.4 research notebook and authorised frozen input bundle for frozen inference.\n3. For training reproduction, use the original V4.1 pipeline with the authorised datasets.\n4. Only execute hardware experiments after credits, credentials and budget have been confirmed.")
    st.markdown("#### Download Aggregate Evidence")
    options=sorted(data)
    selected=st.selectbox("Evidence Table",options)
    display_table(data[selected].head(100),use_container_width=True,hide_index=True)
    st.download_button("Download CSV",data[selected].to_csv(index=False),selected+".csv")
    if (ROOT/"RESEARCH_SCOPE.md").exists():
        st.download_button("Download Research Scope",(ROOT/"RESEARCH_SCOPE.md").read_bytes(),"RESEARCH_SCOPE.md")
    st.caption("Do not publish private frozen inputs, credentials, provider job IDs or unauthorised raw datasets.")
