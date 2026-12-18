"""Historical V4.1 evidence; no training or hardware submission."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def historical_charts(d):
    out=[]
    def add(key,fig): 
        fig.update_layout(template='plotly_white',font=dict(family='Arial',size=13),margin=dict(l=45,r=30,t=75,b=45))
        out.append((key,fig))
    a=d['supervised_split_counts']; a=a[a.distribution.isna()].melt(id_vars=['dataset','partition'],value_vars=['attack','benign'],var_name='class',value_name='class_nodes')
    add('13_split_balance',px.bar(a,x='partition',y='class_nodes',color='class',facet_row='dataset',title='V4.1 • Central split class counts',height=550))
    a=d['clients'].melt(id_vars=['dataset','distribution','client'],value_vars=['attack','benign'],var_name='class',value_name='class_nodes')
    add('14_client_balance',px.bar(a,x='client',y='class_nodes',color='class',facet_row='dataset',facet_col='distribution',title='V4.1 • IID/non-IID client class balance',height=550))
    a=d['federated_round_validation']; a=a[a.stress.astype(str).str.lower()=='false']; a=a.groupby(['dataset','tag','round'],as_index=False).val_ap.mean()
    add('15_fl_convergence',px.line(a,x='round',y='val_ap',color='tag',facet_row='dataset',title='V4.1 • Validation average precision by FL round (available seeds)',height=650))
    a=d['communication']; a=a[a.stress.astype(str).str.lower()=='false']; a=a.groupby(['dataset','tag','round'],as_index=False).cumulative_mb.mean()
    add('16_communication',px.line(a,x='round',y='cumulative_mb',color='tag',facet_row='dataset',title='V4.1 • Cumulative model communication per run (MB)',height=650))
    for key,col,num in [('shapley','mean_abs_shap','17'),('occlusion','mean_abs_change','18')]:
        a=d[key].groupby(['dataset','tag','model','feature'],as_index=False)[col].mean()
        a=a.sort_values(col,ascending=False).groupby(['dataset','model']).head(10)
        add(num+'_'+key,px.bar(a,x=col,y='feature',color='model',facet_row='dataset',facet_col='model',orientation='h',hover_data=['tag'],title='V4.1 • '+('Approximate Shapley attribution' if key=='shapley' else 'Feature occlusion')+' (top 10; different FL settings, not paired)',height=850))
    a=d['explanation_fidelity']; 
    add('19_fidelity',px.line(a,x='k',y='mean_abs_change',color='arm',facet_row='dataset',facet_col='tag',markers=True,title='V4.1 • Explanation fidelity: top/random/bottom interventions',height=600))
    add('20_rca',px.bar(d['rca_summary'],x='dataset',y='count',color='measure',barmode='group',title='V4.1 • Heuristic RCA candidates, not confirmed origins'))
    add('21_rca_lag',px.histogram(d['rca_lag'],x='lag_seconds',color='dataset',nbins=15,title='V4.1 • Observed candidate propagation lag (DataSense had no candidates)'))
    a=d['twin'].copy(); a['class']=a.y.map({0:'Benign',1:'Attack'});a=a.melt(id_vars=['dataset','class'],value_vars=['mean_trust','mean_score','action_rate'],var_name='measure',value_name='value')
    add('22_twin',px.bar(a,x='measure',y='value',color='class',facet_row='dataset',barmode='group',title='V4.1 • Offline digital-twin replay summaries',height=550))
    a=d['qaoa_scale_validation']; a=a.melt(id_vars=['dataset','size'],value_vars=['greedy_gap','optimality_gap'],var_name='method',value_name='gap')
    add('23_qaoa_gap',px.box(a,x='size',y='gap',color='method',facet_row='dataset',points='all',title='V4.1 • Simulated QAOA and greedy optimality gaps',height=600))
    a=d['qaoa_constrained_validation'].melt(id_vars=['dataset','size'],value_vars=['feasible_probability','optimal_probability'],var_name='probability',value_name='value')
    add('24_qaoa_probability',px.strip(a,x='size',y='value',color='probability',facet_row='dataset',title='V4.1 • Constrained QAOA feasibility and optimal-state probability',height=600))
    a=d['qaoa_scale_validation'];add('25_qaoa_runtime',px.scatter(a,x='size',y='qaoa_fit_seconds',color='dataset',title='V4.1 • Simulated QAOA fit time (not QPU time)'))
    a=d['response'];a=a[a.status=='evaluated'].groupby(['dataset','method','efficacy','arm'],as_index=False)[['synthetic_recovery','benign_intervention','service_proxy']].mean()
    add('26_recovery_tradeoff',px.scatter(a,x='benign_intervention',y='synthetic_recovery',color='method',symbol='efficacy',facet_row='dataset',hover_data=['service_proxy','arm'],title='V4.1 • Synthetic recovery vs benign intervention (assumed efficacy)',height=600))
    a=d['stateful_recovery_proxy'].groupby(['dataset','method','assumed_efficacy'],as_index=False)[['verified_fraction_of_attack_actions','mean_service_proxy']].mean()
    add('27_recovery_proxy',px.bar(a,x='method',y='verified_fraction_of_attack_actions',color='assumed_efficacy',facet_row='dataset',barmode='group',title='V4.1 • Simulated verification fraction (not real incident recovery)',height=600))
    a=d['inference_latency'];a=a[a.tag.str.contains('central_gnn|central_qgnn|fed_gnn_iid_fedavg|fed_qgnn_iid_fedavg')]; 
    add('28_latency',px.box(a,x='median_ms_per_node',y='tag',color='dataset',log_x=True,points='all',title='V4.1 • Local simulator/classical inference time per node',height=650))
    a=d['training_cost'];a=a[a.tag.str.contains('central_gnn|central_qgnn|fed_gnn_iid_fedavg|fed_qgnn_iid_fedavg')]
    add('29_training_cost',px.scatter(a,x='parameters',y='train_seconds',color='tag',facet_row='dataset',log_y=True,title='V4.1 • Model size versus local training time',height=600))
    return out
