# FED-QXSec interactive pipeline update

Replace root app.py in your existing FED-QXSec GitHub repository. Leave charts.py, simulator.py, data/, RESEARCH_SCOPE.md unchanged. Keep the existing .streamlit/config.toml or upload the included light theme file. The app uses Streamlit fragments and requires Streamlit 1.41 or later; if your requirements file is older, use the included requirements.txt. Reboot Streamlit if it does not automatically reload.

Homepage: six cards above the 13-stage experimental evidence replay. Click Run replay; the current stage pulses, then the next stage is reviewed. Pause, resume and reset are supported. Click any stage to view its evidence even when not replaying. The stage detail has a separate dataset filter. During replay the dataset selection is fixed, so the logs are comparable. Changing pages pauses replay.

Replay reviews archived aggregate CSV rows, not new training, raw datasets, QPU jobs or full pipeline execution. The stage's scope remains implemented/simulated/partial/prototype after the animation ends. No AWS, Haiqu credentials or costs. The separate public quantum sandbox is synthetic.

Existing data files remain unchanged.
