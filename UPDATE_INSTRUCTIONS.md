# FED-QXSec Professional Research Portal

1. Extract this update package.
2. Replace the GitHub repository's root app.py and requirements.txt with the included files. Minimum Streamlit version is 1.45 (Material Symbols).
3. Replace .streamlit/config.toml with the included theme. If GitHub does not show the hidden folder, create/edit the file at that exact path.
4. Leave charts.py, simulator.py, RESEARCH_SCOPE.md and the entire data/ folder unchanged.
5. Commit the changes; reboot the Streamlit app if it does not reload.

The homepage now contains a separate button for Interactive Experimental Pipeline. The workspace presents a connected board and synchronized evidence inspector side by side. Use Run Replay, Pause and Reset. Choose replay speed before starting; select a module to pause and inspect its output. Dataset selection is fixed while a replay is in progress; Reset unlocks it. Charts are based on existing CSVs and each stage explains historical input, processing, output, interpretation and limitations. If no result exists (e.g. TON IoT physical sensor fusion), the workspace explicitly says so. The selected chart updates automatically when the replay advances.

The new theme uses Times New Roman with serif fallback, cream/ivory backgrounds, ink navy and teal with muted red/gold accents. Native Material icons are used for each process. Displayed table headings are title cased, while downloadable CSV schemas are unchanged. The visual replay is not an actual model training or quantum hardware execution. No additional experiments or API credentials are required.

Local validation exercised the page/stage logic and Plotly chart generation; actual Streamlit browser rendering is not tested in this environment.
