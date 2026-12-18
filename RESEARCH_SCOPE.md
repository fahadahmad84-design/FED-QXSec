# Research scope and evidence map

| Component | Evidence | Limitations |
|---|---|---|
| Dataset | V4.1 DataSense logs/network and TON IoT processed network | No TON physical telemetry; source confounding possible |
| Preprocessing | V4.1 chronological splitting, training-only transforms | Original datasets needed for reproduction |
| Sensor fusion | DataSense log-derived/network features | Not independently verified physical sensor fusion; TON network only |
| Dynamic graph | Windowed directed communication graph | Not live continuous topology |
| GNN | Classical graph encoders and controls | Historical training |
| QML | Angle encoding, RY/RZ variational circuits, entangling ring | V4.4 frozen circuits only, no new training |
| FL | IID/non-IID four-client simulation, FedAvg/FedProx/trust | No real distributed deployment |
| XAI | Edge/feature occlusion and approximate permutation Shapley values | Not formal GNNExplainer/SHAP; classical non-IID vs quantum IID explanations not matched |
| RCA | Alert candidates and temporal paths | No causal ground truth |
| Digital twin | Offline replay | No live synchronisation |
| QAOA | Simulated mitigation cost, exact/greedy controls | Not hardware validated |
| Self-healing | Synthetic response and recovery proxies under assumed efficacy | No physical remediation |
| Evaluation | Five-seed test, noise, crosschecks, frozen pilots | No measured QPU output or independent deployment confirmation |
