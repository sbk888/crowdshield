"""CrowdShield AI — Page 5: Alerts"""
from __future__ import annotations
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_ui import inject_css
from backend import load_timeline

st.set_page_config(page_title="Alerts · CrowdShield AI", page_icon="🔔", layout="wide")
inject_css()

st.markdown('<div class="cs-hero"><h1>🔔 Alert Center</h1><p>HIGH crowd events — smart-deduplicated, not triggered on every frame</p></div>', unsafe_allow_html=True)

data = load_timeline()
if data is None:
    st.warning("No analysis data found. Run a Video Analysis first.")
    st.stop()

alerts     = data.get("alerts", [])
thresholds = data.get("thresholds", {"moderate":6,"high":10})
high_t     = thresholds.get("high", 10)

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total Alerts",   len(alerts))
c2.metric("HIGH Threshold", f"{high_t}+ people")
c3.metric("HIGH Duration",  f'{data.get("high_duration",0):.2f}s')
c4.metric("Video Duration", f'{data.get("duration",0):.2f}s')

st.divider()

alert_clear = thresholds.get("alert_clear_seconds", 1.0)
st.markdown(f"""
<div class="cs-card" style="margin-bottom:1.4rem;">
  <strong>Smart Alert Logic</strong>
  <p style="margin:.4rem 0 0;">A new HIGH alert triggers only when crowd first reaches <strong style="color:#f8fafc;">{high_t}+</strong> people.
  It clears only after the crowd stays below {high_t} for <strong style="color:#f8fafc;">{alert_clear:.1f}s</strong> — preventing duplicate alerts from momentary fluctuations.</p>
</div>""", unsafe_allow_html=True)

if not alerts:
    st.markdown("""
    <div style="background:rgba(16,185,129,.08);border:1.5px solid rgba(16,185,129,.25);border-radius:12px;padding:2.5rem;text-align:center;margin-top:1rem;">
      <div style="font-size:2.5rem;margin-bottom:.5rem;">✅</div>
      <strong style="color:#34d399;font-size:1.05rem;">No HIGH Crowd Alerts</strong>
      <p style="color:#64748b;margin-top:.4rem;">Crowd remained within safe or moderate levels throughout the video.</p>
    </div>""", unsafe_allow_html=True)
else:
    st.markdown(f'### {len(alerts)} HIGH Crowd Alert{"s" if len(alerts)>1 else ""} Detected')
    for a in alerts:
        s = f"{int(a['start_time']//60):02d}:{a['start_time']%60:05.2f}"
        e = f"{int(a['end_time']//60):02d}:{a['end_time']%60:05.2f}"
        st.markdown(f"""
        <div class="cs-alert">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;">
            <div>
              <div style="font-size:.68rem;font-weight:700;color:#fb7185;text-transform:uppercase;letter-spacing:.1em;">Alert #{a['event_number']:02d}</div>
              <div style="font-size:.98rem;font-weight:700;color:#f8fafc;margin:.2rem 0;">High Crowd Detected — {a['peak_people']} people at peak</div>
              <div style="font-size:.82rem;color:#64748b;">Time: {s} → {e} &nbsp;·&nbsp; Duration: {a['duration']:.2f}s &nbsp;·&nbsp; Status: Cleared</div>
            </div>
            <span class="cs-badge cs-badge-high">HIGH</span>
          </div>
        </div>""", unsafe_allow_html=True)

    st.divider()
    st.markdown("## Alert Timeline")
    st.caption("People count over time — shaded regions mark active HIGH crowd alert periods.")
    timeline = data.get("timeline", [])
    if timeline:
        import pandas as pd
        df = pd.DataFrame(timeline)
        try:
            import altair as alt
            base = alt.Chart(df).mark_line(color="#818cf8",strokeWidth=2).encode(
                x=alt.X("time:Q",title="Time (seconds)"),
                y=alt.Y("people:Q",title="People Count"),
                tooltip=["time:Q","people:Q","level:N"],
            )
            shade_rows = [{"start":a["start_time"],"end":a["end_time"]} for a in alerts]
            shade_df   = pd.DataFrame(shade_rows)
            shade = alt.Chart(shade_df).mark_rect(color="#f43f5e",opacity=0.12).encode(x="start:Q",x2="end:Q")
            combined = (shade+base).properties(height=280).configure_view(
                strokeWidth=0,fill="#0f0f1a"
            ).configure_axis(gridColor="#1e293b",labelColor="#64748b",titleColor="#64748b")
            st.altair_chart(combined, use_container_width=True)
            st.caption("Red shaded regions = active HIGH crowd alert period")
        except Exception:
            st.line_chart(df.set_index("time")["people"], height=260)
