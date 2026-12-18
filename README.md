# FED-QXSec research portal

A companion to FED-QXSec V4.4; historical results only. This app has no cloud credentials, paid APIs, or QPU submission. The educational quantum sandbox is synthetic, not trained-model inference.

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository and upload the contents of this folder (app.py, charts.py, simulator.py, requirements.txt, data/).
2. Visit https://share.streamlit.io and sign in with GitHub.
3. Create an app, select repo and branch, and set entry point to app.py.
4. Deploy. No secrets required. Free hosting subject to platform usage/resource limits.

Local: python -m pip install -r requirements.txt; streamlit run app.py.

## Evidence provenance
V4.1 historical tables extracted from the V4.3 extended archive (results (9).zip). V4.3 paired metrics and readiness copied from the compact V4.4 input. No raw packet/sensor data, device IDs, model inputs or credentials are included. Check dataset licences, institutional/IP approval, and publication embargo before making this repository public. Do not publish the private notebook input bundle. Full training requires original V4.1 pipeline and datasets.
