# CrowdShield AI

> AI-powered crowd safety monitoring — YOLO11n detection, smart alerts, deep analytics

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

---

## What It Does

CrowdShield AI analyzes crowd video footage using YOLO11n to:
- **Detect and count** people in every frame
- **Classify crowd level** as SAFE / MODERATE / HIGH
- **Generate smart alerts** — HIGH events, not per-frame noise
- **Produce analytics** — timeline charts, distributions, alert history
- **Generate reports** — downloadable video, text report, and JSON

---

## Dashboard Pages

| Page | Purpose |
|---|---|
| Overview | Metrics, mini chart, recent alerts, quick actions |
| Video Analysis | Upload video, run YOLO analysis, view results |
| Live Monitoring | Latest-analysis snapshot in monitoring layout |
| Crowd Analytics | Altair charts — timeline, level distribution, histogram |
| Alerts | Deduplicated HIGH crowd alerts with shaded timeline |
| Reports | Download video, report, JSON + full preview |
| Settings | Configure thresholds, persisted to settings.json |

---

## Crowd Levels

| Level | Threshold |
|---|---|
| SAFE | 0 – 5 people |
| MODERATE | 6 – 9 people |
| HIGH | 10+ people |

**Smart Alert Logic** — A HIGH alert triggers only when the crowd *first* reaches the threshold. It clears only after the crowd stays below the threshold for 1 second (configurable). This avoids duplicate alerts on every frame.

---

## Tech Stack

- **Python 3.10+**
- **YOLO11n** via Ultralytics
- **OpenCV** for video processing
- **Streamlit** for the web dashboard
- **Altair** for interactive charts
- **Pandas** for data handling

---

## Project Structure

```
CrowdShield/
├── dashboard.py          ← Streamlit entry point
├── backend.py            ← Core YOLO detection engine
├── detect.py             ← CLI wrapper (python detect.py)
├── shared_ui.py          ← Design system CSS + sidebar
├── requirements.txt      ← Python dependencies
├── settings.json         ← Persisted user settings
├── yolo11n.pt            ← YOLO model weights
├── .streamlit/
│   └── config.toml       ← Dark theme config
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Video_Analysis.py
│   ├── 3_Live_Monitoring.py
│   ├── 4_Crowd_Analytics.py
│   ├── 5_Alerts.py
│   ├── 6_Reports.py
│   └── 7_Settings.py
├── Videos/
│   └── crowd.mp4
└── output/
    ├── crowdshield_result.mp4
    ├── crowd_report.txt
    └── crowd_timeline.json
```

---

## Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Start the dashboard
streamlit run dashboard.py

# Run detection only (CLI)
python detect.py
```

---

## Deploy on Streamlit Community Cloud

> **Note: This app cannot be deployed on Vercel** (Vercel does not support Python servers).
> Use **[Streamlit Community Cloud](https://share.streamlit.io)** — free, purpose-built for Streamlit.

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app**
4. Select your GitHub repo
5. Set main file: `dashboard.py`
6. Click **Deploy**

> **Important:** The `yolo11n.pt` model file (5.4 MB) must be in the repo for the app to work.
> If GitHub blocks it due to size, use [Git LFS](https://git-lfs.com/).
