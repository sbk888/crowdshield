"""CrowdShield AI — Page 7: Settings"""
from __future__ import annotations
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_ui import inject_css
from backend import load_settings, save_settings

st.set_page_config(page_title="Settings · CrowdShield AI", page_icon="⚙️", layout="wide")
inject_css()

st.markdown('<div class="cs-hero"><h1>⚙️ Settings</h1><p>Configure detection thresholds — changes apply to all future analyses</p></div>', unsafe_allow_html=True)

current = load_settings()

st.markdown("## Detection Thresholds")
st.caption("Define when a crowd is classified as MODERATE or HIGH. Used by both the CLI and the dashboard.")

col_a, col_b = st.columns(2, gap="large")

with col_a:
    st.markdown('<div class="cs-setting-card"><div class="title">MODERATE Threshold</div><div class="desc">Crowd becomes MODERATE when people ≥ this value. Default: 6</div></div>', unsafe_allow_html=True)
    mod_val = st.number_input("MODERATE threshold (people)", min_value=1, max_value=50,
                               value=int(current["moderate_threshold"]), step=1, key="mod_t")

with col_b:
    st.markdown('<div class="cs-setting-card"><div class="title">HIGH Threshold</div><div class="desc">Crowd becomes HIGH when people ≥ this value. Default: 10</div></div>', unsafe_allow_html=True)
    high_val = st.number_input("HIGH threshold (people)", min_value=2, max_value=100,
                                value=int(current["high_threshold"]), step=1, key="high_t")

st.markdown("## Alert Recovery")
st.markdown('<div class="cs-setting-card"><div class="title">Alert Clear Delay</div><div class="desc">Seconds the crowd must stay below the HIGH threshold before the alert clears. Default: 1.0s. Increase to avoid flicker in dense crowds.</div></div>', unsafe_allow_html=True)
clear_val = st.slider("Alert clear delay (seconds)", min_value=0.5, max_value=10.0,
                       value=float(current["alert_clear_seconds"]), step=0.5, key="clear_s")

st.divider()

valid = True
if mod_val >= high_val:
    st.error(f"MODERATE threshold ({mod_val}) must be less than HIGH threshold ({high_val}).")
    valid = False

st.markdown("## Preview — Crowd Level Rules")
r1,r2,r3 = st.columns(3)
r1.markdown(f'<div class="cs-level-card" style="background:rgba(16,185,129,.08);border:1px solid rgba(16,185,129,.25);"><div style="color:#34d399;font-weight:800;">SAFE</div><div style="color:#64748b;font-size:.84rem;margin-top:.3rem;">0 – {mod_val-1} people</div></div>', unsafe_allow_html=True)
r2.markdown(f'<div class="cs-level-card" style="background:rgba(245,158,11,.08);border:1px solid rgba(245,158,11,.25);"><div style="color:#fbbf24;font-weight:800;">MODERATE</div><div style="color:#64748b;font-size:.84rem;margin-top:.3rem;">{mod_val} – {high_val-1} people</div></div>', unsafe_allow_html=True)
r3.markdown(f'<div class="cs-level-card" style="background:rgba(244,63,94,.08);border:1px solid rgba(244,63,94,.25);"><div style="color:#fb7185;font-weight:800;">HIGH</div><div style="color:#64748b;font-size:.84rem;margin-top:.3rem;">{high_val}+ people</div></div>', unsafe_allow_html=True)

st.divider()

btn_col, reset_col, _ = st.columns([1,1,3])
with btn_col:
    if st.button("💾 Save Settings", disabled=not valid, use_container_width=True):
        save_settings({"moderate_threshold":mod_val,"high_threshold":high_val,"alert_clear_seconds":clear_val})
        st.success("Settings saved. They will apply to all future analyses.")
with reset_col:
    if st.button("↩ Reset Defaults", use_container_width=True):
        save_settings({"moderate_threshold":6,"high_threshold":10,"alert_clear_seconds":1.0})
        st.success("Settings reset to defaults.")
        st.rerun()

st.markdown("## Currently Saved")
saved = load_settings()
st.markdown(f"""
<div class="cs-card">
  MODERATE: <strong style="color:#fbbf24;">{saved['moderate_threshold']} people</strong> &nbsp;·&nbsp;
  HIGH: <strong style="color:#fb7185;">{saved['high_threshold']} people</strong> &nbsp;·&nbsp;
  Alert clear delay: <strong style="color:#f8fafc;">{saved['alert_clear_seconds']}s</strong>
</div>""", unsafe_allow_html=True)
