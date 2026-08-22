"""
CrowdShield AI — Main entry point.
Run: streamlit run dashboard.py
"""
from __future__ import annotations
from pathlib import Path
import sys
import streamlit as st

st.set_page_config(
    page_title="CrowdShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared_ui import inject_css
inject_css()

BASE_DIR   = Path(__file__).resolve().parent
model_ok   = (BASE_DIR / "yolo11n.pt").exists()
output_dir = BASE_DIR / "output"
results_ok = all((output_dir / f).exists() for f in
                 ["crowdshield_result.mp4", "crowd_report.txt", "crowd_timeline.json"])

with st.sidebar:
    st.markdown("**System Status**")
    st.markdown(
        f"{'🟢' if model_ok else '🔴'} AI Model &nbsp;&nbsp;"
        f"{'🟢' if results_ok else '🟡'} Analysis Data",
        unsafe_allow_html=True,
    )
    st.caption("v1.0 · YOLO11n")

st.markdown("""
<div class="cs-hero">
  <h1>🛡️ CrowdShield AI</h1>
  <p>AI-powered crowd safety monitoring — real-time detection, smart alerts &amp; deep analytics</p>
</div>
""", unsafe_allow_html=True)

st.info("👈 Use the **sidebar** to navigate: Overview · Video Analysis · Live Monitoring · Analytics · Alerts · Reports · Settings")

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown('<div class="cs-card"><strong>🎯 YOLO11n Detection</strong><p style="margin-top:.5rem;">State-of-the-art YOLO11n model detects and counts people in every video frame.</p></div>', unsafe_allow_html=True)
with c2:
    st.markdown('<div class="cs-card"><strong>⚡ Smart Alerts</strong><p style="margin-top:.5rem;">HIGH crowd alerts with configurable recovery thresholds — not triggered on every frame.</p></div>', unsafe_allow_html=True)
with c3:
    st.markdown('<div class="cs-card"><strong>📊 Rich Analytics</strong><p style="margin-top:.5rem;">Timeline charts, level distributions, alert summaries and downloadable reports.</p></div>', unsafe_allow_html=True)