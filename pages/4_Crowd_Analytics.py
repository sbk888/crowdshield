"""CrowdShield AI — Page 4: Crowd Analytics"""
from __future__ import annotations
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_ui import inject_css
from backend import load_timeline

st.set_page_config(page_title="Crowd Analytics · CrowdShield AI", page_icon="📈", layout="wide")
inject_css()

st.markdown('<div class="cs-hero"><h1>📈 Crowd Analytics</h1><p>Deep-dive charts and statistics from the most recent analysis</p></div>', unsafe_allow_html=True)

data = load_timeline()
if data is None:
    st.warning("No analysis data found. Run a Video Analysis first.")
    st.stop()

import pandas as pd
from collections import Counter

timeline   = data.get("timeline", [])
alerts     = data.get("alerts", [])
thresholds = data.get("thresholds", {"moderate": 6, "high": 10})
high_t     = thresholds.get("high", 10)
mod_t      = thresholds.get("moderate", 6)

if not timeline:
    st.warning("Timeline data is empty.")
    st.stop()

df = pd.DataFrame(timeline)

# ── Summary metrics ──────────────────────────────────────────
c1,c2,c3,c4,c5,c6,c7 = st.columns(7)
c1.metric("Average",       f'{data.get("average_people",0):.2f}')
c2.metric("Maximum",       data.get("maximum_people",0))
c3.metric("Minimum",       data.get("minimum_people",0))
c4.metric("HIGH Events",   data.get("high_events",0))
c5.metric("HIGH Duration", f'{data.get("high_duration",0):.2f}s')
c6.metric("Duration",      f'{data.get("duration",0):.2f}s')
c7.metric("Frames",        data.get("frames_processed",0))

st.divider()

# ── Chart 1: People count over time ─────────────────────────
st.markdown("## People Count Over Time")
st.caption("Each point = one video frame. Threshold lines show MODERATE and HIGH boundaries.")
try:
    import altair as alt
    chart_df = df[["time","people"]].copy()
    base = alt.Chart(chart_df).mark_line(
        color="#818cf8", strokeWidth=2, interpolate="monotone"
    ).encode(
        x=alt.X("time:Q", title="Time (seconds)"),
        y=alt.Y("people:Q", title="People Count"),
        tooltip=["time:Q","people:Q"],
    )
    high_line = alt.Chart(pd.DataFrame({"y":[high_t]})).mark_rule(color="#fb7185",strokeDash=[6,3],strokeWidth=1.5).encode(y="y:Q")
    mod_line  = alt.Chart(pd.DataFrame({"y":[mod_t]})).mark_rule(color="#fbbf24",strokeDash=[4,3],strokeWidth=1.2).encode(y="y:Q")
    combined  = (base + high_line + mod_line).properties(height=300).configure_view(
        strokeWidth=0, fill="#0f0f1a"
    ).configure_axis(gridColor="#1e293b",labelColor="#64748b",titleColor="#64748b",domainColor="#1e293b")
    st.altair_chart(combined, use_container_width=True)
    st.caption("— Red dashed: HIGH threshold  · — Yellow dashed: MODERATE threshold")
except Exception:
    st.line_chart(df.set_index("time")["people"], height=280, use_container_width=True)

st.divider()

col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.markdown("## Crowd Level Over Time")
    level_map = {"SAFE":0,"MODERATE":1,"HIGH":2}
    df["level_num"] = df["level"].map(level_map)
    try:
        level_chart = alt.Chart(df).mark_area(opacity=0.65,interpolate="step-after").encode(
            x=alt.X("time:Q",title="Time (seconds)"),
            y=alt.Y("level_num:Q",title="Level (0=SAFE 1=MOD 2=HIGH)",scale=alt.Scale(domain=[0,2.5])),
            color=alt.Color("level:N",scale=alt.Scale(
                domain=["SAFE","MODERATE","HIGH"],range=["#34d399","#fbbf24","#fb7185"]),
                legend=alt.Legend(title="Crowd Level")),
            tooltip=["time:Q","people:Q","level:N"],
        ).properties(height=260).configure_view(
            strokeWidth=0,fill="#0f0f1a"
        ).configure_axis(gridColor="#1e293b",labelColor="#64748b",titleColor="#64748b").configure_legend(labelColor="#64748b",titleColor="#64748b")
        st.altair_chart(level_chart, use_container_width=True)
    except Exception:
        st.bar_chart(df.set_index("time")["level_num"], height=260)

with col_right:
    st.markdown("## Level Distribution")
    counts = Counter(df["level"].tolist())
    total  = sum(counts.values())
    dist_df = pd.DataFrame({
        "Level":      ["SAFE","MODERATE","HIGH"],
        "Frames":     [counts.get("SAFE",0),counts.get("MODERATE",0),counts.get("HIGH",0)],
        "Percentage": [round(100*counts.get(l,0)/total,1) for l in ["SAFE","MODERATE","HIGH"]],
    })
    st.dataframe(dist_df, use_container_width=True, hide_index=True)

    for _,row in dist_df.iterrows():
        lv,pct = row["Level"],row["Percentage"]
        color = {"SAFE":"#34d399","MODERATE":"#fbbf24","HIGH":"#fb7185"}.get(lv,"#94a3b8")
        st.markdown(f"""
        <div style="margin-bottom:.6rem;">
          <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
            <span style="color:{color};font-weight:700;font-size:.84rem;">{lv}</span>
            <span style="color:#64748b;font-size:.84rem;">{pct}%</span>
          </div>
          <div style="background:#1e293b;border-radius:4px;height:6px;">
            <div style="background:{color};width:{pct}%;height:6px;border-radius:4px;"></div>
          </div>
        </div>""", unsafe_allow_html=True)

st.divider()

st.markdown("## HIGH Crowd Periods")
if alerts:
    rows = []
    for a in alerts:
        s = f"{int(a['start_time']//60):02d}:{a['start_time']%60:05.2f}"
        e = f"{int(a['end_time']//60):02d}:{a['end_time']%60:05.2f}"
        rows.append({"Alert #":a["event_number"],"Start":s,"End":e,"Duration (s)":f"{a['duration']:.2f}","Peak People":a["peak_people"]})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.info("No HIGH crowd periods were recorded.")

st.markdown("## People Count Frequency")
try:
    hist_df = df["people"].value_counts().reset_index()
    hist_df.columns = ["People Count","Frames"]
    hist_df = hist_df.sort_values("People Count")
    bar = alt.Chart(hist_df).mark_bar(color="#6366f1",opacity=0.85).encode(
        x=alt.X("People Count:Q",title="Number of People"),
        y=alt.Y("Frames:Q",title="Number of Frames"),
        tooltip=["People Count:Q","Frames:Q"],
    ).properties(height=220).configure_view(
        strokeWidth=0,fill="#0f0f1a"
    ).configure_axis(gridColor="#1e293b",labelColor="#64748b",titleColor="#64748b")
    st.altair_chart(bar, use_container_width=True)
except Exception:
    st.bar_chart(df["people"].value_counts().sort_index(), height=200)
