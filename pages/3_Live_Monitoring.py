"""CrowdShield AI — Page 3: Live Monitoring"""
from __future__ import annotations
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_ui import inject_css
from backend import load_timeline

st.set_page_config(page_title="Live Monitoring · CrowdShield AI", page_icon="📡", layout="wide")
inject_css()

st.markdown('<div class="cs-hero"><h1>📡 Live Monitoring</h1><p>Latest analysis snapshot — reflects most recent processed data</p></div>', unsafe_allow_html=True)

st.markdown('<div class="cs-notice">📌 <strong>Snapshot Mode</strong> — Displays data from the most recently analyzed video. Not a live webcam feed. Run a new analysis to update.</div>', unsafe_allow_html=True)

data = load_timeline()
if data is None:
    st.warning("No analysis data available. Please run a video analysis first.")
    st.stop()

timeline   = data.get("timeline", [])
alerts     = data.get("alerts", [])
thresholds = data.get("thresholds", {"moderate": 6, "high": 10})
high_t     = thresholds.get("high", 10)

last_entry = timeline[-1] if timeline else {}
last_count = last_entry.get("people", 0)
last_level = last_entry.get("level", "SAFE")
last_time  = last_entry.get("time", 0.0)
last_alert = len(alerts) > 0 and alerts[-1]["end_time"] >= (data.get("duration", 0) - 1.5)

level_colors = {"SAFE": "#34d399", "MODERATE": "#fbbf24", "HIGH": "#fb7185"}
lc = level_colors.get(last_level, "#94a3b8")
level_bgs   = {"SAFE": "rgba(16,185,129,.08)", "MODERATE": "rgba(245,158,11,.08)", "HIGH": "rgba(244,63,94,.08)"}
lb = level_bgs.get(last_level, "rgba(255,255,255,.03)")

left, right = st.columns([1, 1.4], gap="large")

with left:
    st.markdown(f"""
    <div class="cs-card" style="border-top:3px solid {lc};text-align:center;padding:2rem 1.5rem;">
      <div style="color:{lc};font-size:.75rem;font-weight:700;text-transform:uppercase;letter-spacing:.12em;margin-bottom:.6rem;">Current Crowd Level</div>
      <div style="font-size:3.2rem;font-weight:800;color:{lc};letter-spacing:.04em;">{last_level}</div>
      <div style="color:#64748b;font-size:.85rem;margin-top:.8rem;">{last_count} people detected at {last_time:.2f}s</div>
    </div>""", unsafe_allow_html=True)

    if last_alert:
        st.markdown(f"""
        <div style="background:rgba(244,63,94,.08);border:1.5px solid rgba(244,63,94,.3);border-radius:12px;padding:1rem;text-align:center;margin-bottom:1rem;animation:pulse-glow 2s ease-in-out infinite;">
          <strong style="color:#fb7185;">HIGH CROWD ALERT ACTIVE</strong><br>
          <span style="color:#64748b;font-size:.83rem;">Alert #{alerts[-1]['event_number']} · Peak: {alerts[-1]['peak_people']} people</span>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:rgba(16,185,129,.08);border:1.5px solid rgba(16,185,129,.25);border-radius:12px;padding:1rem;text-align:center;margin-bottom:1rem;">
          <strong style="color:#34d399;">No Active Alert</strong><br>
          <span style="color:#64748b;font-size:.83rem;">Crowd within acceptable range</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("## Session Stats")
    c1, c2 = st.columns(2)
    c1.metric("Max Detected",  data.get("maximum_people", 0))
    c2.metric("Avg Detected",  f'{data.get("average_people", 0):.1f}')
    c1.metric("HIGH Events",   data.get("high_events", 0))
    c2.metric("HIGH Duration", f'{data.get("high_duration", 0):.1f}s')

with right:
    st.markdown("## People Count Timeline")
    if timeline:
        import pandas as pd
        df = pd.DataFrame(timeline)
        st.line_chart(df.set_index("time")["people"], height=260, use_container_width=True)

    st.markdown("## Frame Distribution by Level")
    if timeline:
        from collections import Counter
        counts = Counter(e["level"] for e in timeline)
        df_bar = pd.DataFrame({
            "Level":  ["SAFE", "MODERATE", "HIGH"],
            "Frames": [counts.get("SAFE",0), counts.get("MODERATE",0), counts.get("HIGH",0)],
        })
        st.bar_chart(df_bar.set_index("Level"), use_container_width=True, height=200)

st.divider()
st.markdown("## Alert History")
if alerts:
    import pandas as pd
    rows = []
    for a in alerts:
        s = f"{int(a['start_time']//60):02d}:{a['start_time']%60:05.2f}"
        e = f"{int(a['end_time']//60):02d}:{a['end_time']%60:05.2f}"
        rows.append({"Alert #": a["event_number"], "Start": s, "End": e,
                     "Duration (s)": f"{a['duration']:.2f}", "Peak People": a["peak_people"], "Status": "Cleared"})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.info("No HIGH crowd alerts were recorded in this session.")
