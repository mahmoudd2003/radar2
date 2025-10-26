# Arab Trend Radar (Phase 1, v2)
- RSS + Google Trends dashboard for Arab countries
- Sidebar **Edit Feeds** (edit/add/delete countries & feeds)
- Sidebar **Google Trends mapping** (auto-manage ISO-2 codes)
- Manual first run, then optional hourly auto-refresh
- Top Keywords counter from current fetch (≈ last hour)

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Cloud
- Push this folder to GitHub
- New App → select repo → `app.py`
- Python 3.10+
