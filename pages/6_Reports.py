"""CrowdShield AI — Page 6: Reports"""
from __future__ import annotations
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_ui import inject_css
from backend import load_timeline, load_report, RESULT_VIDEO, REPORT_FILE, TIMELINE_FILE

st.set_page_config(page_title="Reports · CrowdShield AI", page_icon="📄", layout="wide")
inject_css()

st.markdown('<div class="cs-hero"><h1>📄 Reports</h1><p>Analysis report preview and file downloads</p></div>', unsafe_allow_html=True)

data   = load_timeline()
report = load_report()

if data is None and report is None:
    st.warning("No report data found. Run a Video Analysis first.")
    st.stop()

# ── Downloads ────────────────────────────────────────────────
st.markdown("## Downloads")
d1,d2,d3 = st.columns(3, gap="large")

with d1:
    st.markdown("""
    <div class="cs-dl-card">
      <div style="font-size:2.2rem;margin-bottom:.6rem;">🎬</div>
      <div style="font-size:.95rem;font-weight:700;color:#f8fafc;margin-bottom:.25rem;">Processed Video</div>
      <div style="font-size:.77rem;color:#64748b;margin-bottom:.9rem;">Annotated video with detection boxes and crowd level overlay</div>
    </div>""", unsafe_allow_html=True)
    if RESULT_VIDEO.exists():
        st.download_button("Download Video (MP4)", RESULT_VIDEO.read_bytes(), "crowdshield_result.mp4", "video/mp4", use_container_width=True)
    else:
        st.caption("Not available — run analysis first")

with d2:
    st.markdown("""
    <div class="cs-dl-card">
      <div style="font-size:2.2rem;margin-bottom:.6rem;">📄</div>
      <div style="font-size:.95rem;font-weight:700;color:#f8fafc;margin-bottom:.25rem;">Crowd Report</div>
      <div style="font-size:.77rem;color:#64748b;margin-bottom:.9rem;">Detailed text summary with statistics, alerts, and threshold rules</div>
    </div>""", unsafe_allow_html=True)
    if REPORT_FILE.exists():
        st.download_button("Download Report (TXT)", REPORT_FILE.read_bytes(), "crowd_report.txt", "text/plain", use_container_width=True)
    else:
        st.caption("Not available — run analysis first")

with d3:
    st.markdown("""
    <div class="cs-dl-card">
      <div style="font-size:2.2rem;margin-bottom:.6rem;">📊</div>
      <div style="font-size:.95rem;font-weight:700;color:#f8fafc;margin-bottom:.25rem;">Timeline Data</div>
      <div style="font-size:.77rem;color:#64748b;margin-bottom:.9rem;">Full per-frame JSON with people count, crowd level, and alert events</div>
    </div>""", unsafe_allow_html=True)
    if TIMELINE_FILE.exists():
        st.download_button("Download Timeline (JSON)", TIMELINE_FILE.read_bytes(), "crowd_timeline.json", "application/json", use_container_width=True)
    else:
        st.caption("Not available — run analysis first")

st.divider()

if data:
    st.markdown("## Video Information")
    c1,c2,c3,c4,c5,c6 = st.columns(6)
    c1.metric("Video",        data.get("video","–"))
    c2.metric("Duration",     f'{data.get("duration",0):.2f}s')
    c3.metric("Frames",       data.get("frames_processed",0))
    c4.metric("FPS",          f'{data.get("fps",0):.1f}')
    c5.metric("Avg People",   f'{data.get("average_people",0):.2f}')
    c6.metric("Max People",   data.get("maximum_people",0))

    st.markdown("## HIGH Crowd Summary")
    c1,c2,c3 = st.columns(3)
    thresholds = data.get("thresholds",{"moderate":6,"high":10})
    c1.metric("HIGH Events",   data.get("high_events",0))
    c2.metric("HIGH Duration", f'{data.get("high_duration",0):.2f}s')
    c3.metric("HIGH Threshold",f'{thresholds.get("high",10)}+ people')

    st.markdown("## Crowd Level Rules")
    mod_t  = thresholds.get("moderate",6)
    high_t = thresholds.get("high",10)
    r1,r2,r3 = st.columns(3)
    r1.markdown(f'<div class="cs-level-card" style="background:rgba(16,185,129,.08);border:1px solid rgba(16,185,129,.25);"><div style="color:#34d399;font-weight:800;font-size:1rem;">SAFE</div><div style="color:#64748b;font-size:.84rem;margin-top:.3rem;">0 – {mod_t-1} people</div></div>', unsafe_allow_html=True)
    r2.markdown(f'<div class="cs-level-card" style="background:rgba(245,158,11,.08);border:1px solid rgba(245,158,11,.25);"><div style="color:#fbbf24;font-weight:800;font-size:1rem;">MODERATE</div><div style="color:#64748b;font-size:.84rem;margin-top:.3rem;">{mod_t} – {high_t-1} people</div></div>', unsafe_allow_html=True)
    r3.markdown(f'<div class="cs-level-card" style="background:rgba(244,63,94,.08);border:1px solid rgba(244,63,94,.25);"><div style="color:#fb7185;font-weight:800;font-size:1rem;">HIGH</div><div style="color:#64748b;font-size:.84rem;margin-top:.3rem;">{high_t}+ people</div></div>', unsafe_allow_html=True)

st.divider()

st.markdown("## Report Preview")
if report:
    with st.expander("View Full Report Text", expanded=True):
        st.code(report, language="text")
else:
    st.info("Report text not available.")

if data:
    alerts = data.get("alerts", [])
    if alerts:
        st.markdown("## Alert Details")
        import pandas as pd
        rows = []
        for a in alerts:
            s = f"{int(a['start_time']//60):02d}:{a['start_time']%60:05.2f}"
            e = f"{int(a['end_time']//60):02d}:{a['end_time']%60:05.2f}"
            rows.append({"Alert #":a["event_number"],"Start":s,"End":e,
                         "Duration (s)":f"{a['duration']:.2f}","Peak People":a["peak_people"],"Status":"Cleared"})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
