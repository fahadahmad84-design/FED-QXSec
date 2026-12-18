"""FED-QXSec evidence explorer. No credentials, remote calls or hardware jobs."""
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from charts import historical_charts
from simulator import circuit_distribution

st.set_page_config(page_title="FED-QXSec | Research portal",layout="wide",page_icon="🔬")
@st.cache_data
def load():return {p.stem:pd.read_csv(p) for p in (Path(__file__).parent/'data').glob('*.csv')}
data=load()
st.title("FED-QXSec | Research portal")
st.caption("Classical and hybrid quantum intrusion detection • DataSense and TON IoT")
st.info("Historical simulator evidence only. No measured QPU results, independent deployment confirmation or general quantum advantage claimed.")
dataset=st.sidebar.selectbox("Dataset",["Both","DataSense","TON IoT"])
d={k:(v[v.dataset==dataset].copy() if dataset!="Both" and 'dataset' in v else v.copy()) for k,v in data.items()}
tabs=st.tabs(["Detection","Federated learning","Explainability & RCA","Twin & mitigation","Resource use","Quantum sandbox","Research scope"])
with tabs[0]:
    p=d['paired_comparison'];policy=st.selectbox("Decision policy",p.policy.unique()); p=p[p.policy==policy]
    pairs=st.multiselect("Configurations",sorted(p.pair.unique()),default=sorted(p.pair.unique()));p=p[p.pair.isin(pairs)]
    st.plotly_chart(px.bar(p.melt(id_vars=['dataset','pair'],value_vars=['classical_f1','quantum_f1'],var_name='model',value_name='F1'),x='pair',y='F1',color='model',facet_row='dataset',barmode='group',title="Full test F1 — matched comparisons",height=680),use_container_width=True)
    st.plotly_chart(px.scatter(p,x='classical_f1',y='quantum_f1',color='dataset',hover_data=['pair','delta'],title="Classical versus quantum F1"),use_container_width=True)
    st.dataframe(p,use_container_width=True,hide_index=True)
    n=d['noise_metrics']; n=n[(n.partition=='test')&(n.noise=='combined')&n.pair.isin(pairs)]
    if len(n):
        agg=n.groupby(['dataset','pair','policy','scale'],as_index=False).f1.mean()
        st.plotly_chart(px.line(agg,x='scale',y='f1',color='policy',facet_row='dataset',line_group='pair',hover_data=['pair'],markers=True,title="Generic combined noise — simulated F1"),use_container_width=True)
    st.download_button("Download filtered comparison CSV",p.to_csv(index=False),"comparison.csv")
# Charts are generated using the same functions as the notebook.
for name,fig in historical_charts(data):
    i=int(name[:2]); idx=1 if i<=16 else 2 if i<=21 else 3 if i<=27 else 4
    # Each historical plot includes both datasets; legends support interactive filtering.
    with tabs[idx]:st.plotly_chart(fig,use_container_width=True,key=name)
with tabs[5]:
    st.subheader("Interactive angle-encoding simulator")
    st.warning("Educational synthetic circuit, not a trained FED-QXSec model, QPU run, or calibrated device noise.")
    q=st.slider("Qubits",2,6,4);depth=st.slider("Variational layers",1,4,2)
    angle=st.slider("Input angle scale (radians)",0.0,3.14,1.0)
    noise=st.slider("Illustrative uniform noise mixture",0.0,0.5,0.05)
    shots=st.select_slider("Shots",[128,256,512,1024,2048,4096],value=1024);seed=st.number_input("Seed",0,10000,42)
    p,sampled=circuit_distribution(q,depth,angle,noise,shots,int(seed))
    a=pd.DataFrame({'bitstring':[format(i,f'0{q}b') for i in range(2**q)],'Ideal':p,'Sampled':sampled})
    st.plotly_chart(px.bar(a.melt(id_vars='bitstring',var_name='distribution',value_name='probability'),x='bitstring',y='probability',color='distribution',barmode='group'),use_container_width=True)
    st.metric("Total variation distance (ideal vs sampled)",f"{np.abs(p-sampled).sum()/2:.4f}")
with tabs[6]:
    st.markdown("""### Evidence boundaries
- **Dataset / preprocessing / graphs / detection:** historical network traffic, DataSense log-derived fusion; no physical sensor stream in TON IoT.
- **Federation:** simulated clients, not geographically distributed infrastructure.
- **Explainability:** approximate permutation Shapley values and occlusion; no formal GNNExplainer or SHAP library validation.
- **RCA:** heuristic temporal candidates, not verified causal ground truth.
- **Digital twin:** offline replay only.
- **QAOA and recovery:** simulated objectives and assumed intervention efficacy only.
- **Hardware:** notebook supports Haiqu/AWS Braket separately; this public app never submits jobs.
- **Reproduction:** use the private V4.4 research notebook and authorised inputs for frozen model inference. Original V4.1 plus raw datasets is needed to reproduce training. All displayed results are historical aggregates.
""")
    st.dataframe(d['hardware_readiness'],use_container_width=True,hide_index=True)
st.sidebar.caption("Dataset selector applies to detection/readiness; historical figures show both datasets for context. Click chart legends to filter.")
