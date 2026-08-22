"""
CrowdShield AI — Shared design system CSS + sidebar injector.
Import this in every page:
    from shared_ui import inject_css
    inject_css()
"""
from __future__ import annotations
import streamlit as st

# ─────────────────────────────────────────────────────────────
# DESIGN SYSTEM  (matches portfolio aesthetic)
# Palette: deep #0a0a0f bg · violet #6366f1 · cyan #06b6d4
# Typography: Inter · glassmorphism cards · gradient text
# ─────────────────────────────────────────────────────────────
GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Reset & root ─────────────────────────────────────────── */
:root {
  --bg0:       #0a0a0f;
  --bg1:       #0f0f1a;
  --bg2:       #141428;
  --glass:     rgba(255,255,255,0.03);
  --glass-border: rgba(255,255,255,0.08);
  --violet:    #6366f1;
  --indigo:    #818cf8;
  --cyan:      #06b6d4;
  --sky:       #38bdf8;
  --emerald:   #10b981;
  --amber:     #f59e0b;
  --rose:      #f43f5e;
  --txt1:      #f8fafc;
  --txt2:      #94a3b8;
  --txt3:      #64748b;
  --radius:    14px;
  --radius-sm: 8px;
  --shadow:    0 8px 32px rgba(99,102,241,0.15);
}

/* ── App background ───────────────────────────────────────── */
.stApp {
  background: var(--bg0) !important;
  font-family: 'Inter', system-ui, sans-serif !important;
}
.stApp::before {
  content: '';
  position: fixed;
  inset: 0;
  background:
    radial-gradient(ellipse 80% 50% at 20% -10%, rgba(99,102,241,.12) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 80% 110%, rgba(6,182,212,.08) 0%, transparent 55%);
  pointer-events: none;
  z-index: 0;
}

/* ── Layout ───────────────────────────────────────────────── */
.block-container {
  max-width: 1360px !important;
  padding: 1.8rem 2.5rem 4rem !important;
  position: relative; z-index: 1;
}

/* ── Sidebar ──────────────────────────────────────────────── */
[data-testid="stSidebar"] {
  background: rgba(10,10,25,.92) !important;
  border-right: 1px solid var(--glass-border) !important;
  backdrop-filter: blur(20px) !important;
}
[data-testid="stSidebarNav"] a {
  color: var(--txt2) !important;
  font-size: .875rem !important;
  border-radius: var(--radius-sm) !important;
  padding: 7px 12px !important;
  transition: all .2s ease !important;
  font-weight: 500 !important;
}
[data-testid="stSidebarNav"] a:hover,
[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: rgba(99,102,241,.15) !important;
  color: var(--indigo) !important;
}

/* ── Metric cards ─────────────────────────────────────────── */
[data-testid="stMetric"] {
  background: var(--glass) !important;
  border: 1px solid var(--glass-border) !important;
  border-radius: var(--radius) !important;
  padding: 1.2rem 1.3rem !important;
  backdrop-filter: blur(12px) !important;
  transition: border-color .25s, box-shadow .25s !important;
}
[data-testid="stMetric"]:hover {
  border-color: rgba(99,102,241,.4) !important;
  box-shadow: 0 0 20px rgba(99,102,241,.12) !important;
}
[data-testid="stMetricLabel"] {
  color: var(--txt2) !important;
  font-size: .72rem !important;
  font-weight: 600 !important;
  text-transform: uppercase !important;
  letter-spacing: .08em !important;
}
[data-testid="stMetricValue"] {
  color: var(--txt1) !important;
  font-size: 1.9rem !important;
  font-weight: 800 !important;
  background: linear-gradient(135deg,#f8fafc,#818cf8);
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  background-clip: text !important;
}

/* ── Buttons ──────────────────────────────────────────────── */
.stButton > button {
  background: linear-gradient(135deg,var(--violet),var(--cyan)) !important;
  color: #fff !important;
  border: none !important;
  border-radius: var(--radius-sm) !important;
  font-weight: 600 !important;
  font-size: .875rem !important;
  padding: .6rem 1.5rem !important;
  transition: opacity .2s, transform .15s !important;
  letter-spacing: .01em !important;
}
.stButton > button:hover {
  opacity: .88 !important;
  transform: translateY(-2px) !important;
}
.stButton > button[kind="secondary"] {
  background: var(--glass) !important;
  border: 1px solid var(--glass-border) !important;
  color: var(--txt1) !important;
}

/* ── Download buttons ─────────────────────────────────────── */
.stDownloadButton > button {
  background: var(--glass) !important;
  border: 1px solid rgba(99,102,241,.4) !important;
  color: var(--indigo) !important;
  font-weight: 600 !important;
  border-radius: var(--radius-sm) !important;
}
.stDownloadButton > button:hover {
  background: rgba(99,102,241,.12) !important;
  border-color: var(--violet) !important;
}

/* ── File uploader ────────────────────────────────────────── */
[data-testid="stFileUploader"] {
  background: var(--glass) !important;
  border: 2px dashed rgba(99,102,241,.35) !important;
  border-radius: var(--radius) !important;
}

/* ── Progress ─────────────────────────────────────────────── */
.stProgress > div > div {
  background: linear-gradient(90deg,var(--violet),var(--cyan)) !important;
  border-radius: 99px !important;
}

/* ── Headings ─────────────────────────────────────────────── */
h1, h2, h3 {
  color: var(--txt1) !important;
  font-weight: 700 !important;
  font-family: 'Inter', sans-serif !important;
}
h1 { font-size: 2rem !important; }
h2 {
  font-size: 1.15rem !important;
  border-bottom: 1px solid var(--glass-border) !important;
  padding-bottom: .45rem !important;
  margin-top: 1.8rem !important;
  color: var(--txt2) !important;
  text-transform: uppercase !important;
  letter-spacing: .06em !important;
  font-weight: 600 !important;
}

/* ── Text ─────────────────────────────────────────────────── */
p, li, label, .stMarkdown { color: var(--txt2) !important; }
strong { color: var(--txt1) !important; }
hr { border-color: var(--glass-border) !important; margin: 1.5rem 0 !important; }

/* ── Alerts ───────────────────────────────────────────────── */
.stAlert { border-radius: var(--radius) !important; font-size: .875rem !important; backdrop-filter: blur(8px) !important; }

/* ── Expanders ────────────────────────────────────────────── */
[data-testid="stExpander"] {
  background: var(--glass) !important;
  border: 1px solid var(--glass-border) !important;
  border-radius: var(--radius) !important;
  backdrop-filter: blur(8px) !important;
}

/* ── Dataframe ────────────────────────────────────────────── */
[data-testid="stDataFrame"] { border-radius: var(--radius) !important; }
iframe[title="st_dataframe"] { background: var(--bg1) !important; }

/* ── Number input ─────────────────────────────────────────── */
.stNumberInput > div > div { background: var(--glass) !important; border-color: var(--glass-border) !important; color: var(--txt1) !important; border-radius: var(--radius-sm) !important; }
.stSlider [data-testid="stSlider"] > div { accent-color: var(--violet) !important; }

/* ── Charts ───────────────────────────────────────────────── */
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {
  background: var(--glass) !important;
  border: 1px solid var(--glass-border) !important;
  border-radius: var(--radius) !important;
  padding: 1rem !important;
  backdrop-filter: blur(8px) !important;
}

/* ── ─── COMPONENT CLASSES ─── ──────────────────────────── */

/* Page header / hero */
.cs-hero {
  background: linear-gradient(135deg,rgba(99,102,241,.12) 0%,rgba(6,182,212,.06) 100%);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius);
  padding: 1.8rem 2rem;
  margin-bottom: 2rem;
  position: relative;
  overflow: hidden;
}
.cs-hero::before {
  content:'';
  position:absolute;
  top:-40px;right:-40px;
  width:200px;height:200px;
  background:radial-gradient(circle,rgba(99,102,241,.25) 0%,transparent 70%);
  pointer-events:none;
}
.cs-hero h1 {
  margin: 0 !important;
  font-size: 1.6rem !important;
  background: linear-gradient(135deg,#f8fafc 30%,#818cf8 80%,#06b6d4 100%);
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  background-clip: text !important;
  font-weight: 800 !important;
}
.cs-hero p { margin: .3rem 0 0 !important; color: var(--txt2) !important; font-size: .92rem !important; }

/* Glass card */
.cs-card {
  background: var(--glass);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius);
  padding: 1.3rem 1.5rem;
  margin-bottom: 1rem;
  backdrop-filter: blur(12px);
  transition: border-color .25s, box-shadow .25s;
}
.cs-card:hover {
  border-color: rgba(99,102,241,.3);
  box-shadow: 0 0 20px rgba(99,102,241,.08);
}
.cs-card strong { color: var(--txt1) !important; }

/* Status banner */
.cs-status-safe {
  background:rgba(16,185,129,.08);
  border:1px solid rgba(16,185,129,.25);
  color:#34d399;
  border-radius:var(--radius);
  padding:1.1rem 1.6rem;
  font-size:1.05rem;
  font-weight:700;
  text-align:center;
  margin-bottom:1.5rem;
  letter-spacing:.04em;
}
.cs-status-moderate {
  background:rgba(245,158,11,.08);
  border:1px solid rgba(245,158,11,.25);
  color:#fbbf24;
  border-radius:var(--radius);
  padding:1.1rem 1.6rem;
  font-size:1.05rem;
  font-weight:700;
  text-align:center;
  margin-bottom:1.5rem;
  letter-spacing:.04em;
}
.cs-status-high {
  background:rgba(244,63,94,.08);
  border:1px solid rgba(244,63,94,.3);
  color:#fb7185;
  border-radius:var(--radius);
  padding:1.1rem 1.6rem;
  font-size:1.05rem;
  font-weight:700;
  text-align:center;
  margin-bottom:1.5rem;
  letter-spacing:.04em;
  animation: pulse-glow 2s ease-in-out infinite;
}
@keyframes pulse-glow {
  0%,100% { box-shadow: 0 0 0 0 rgba(244,63,94,.2); }
  50%      { box-shadow: 0 0 20px 4px rgba(244,63,94,.15); }
}

/* Alert card */
.cs-alert {
  background: rgba(244,63,94,.05);
  border: 1px solid rgba(244,63,94,.2);
  border-left: 3px solid #f43f5e;
  border-radius: var(--radius);
  padding: 1rem 1.3rem;
  margin-bottom: .75rem;
  transition: box-shadow .2s;
}
.cs-alert:hover { box-shadow: 0 0 16px rgba(244,63,94,.12); }

/* Badge chips */
.cs-badge {
  display:inline-block;
  border-radius:99px;
  padding:3px 11px;
  font-size:.72rem;
  font-weight:600;
  letter-spacing:.04em;
}
.cs-badge-safe     { background:rgba(16,185,129,.12); color:#34d399; border:1px solid rgba(16,185,129,.25); }
.cs-badge-moderate { background:rgba(245,158,11,.12); color:#fbbf24; border:1px solid rgba(245,158,11,.25); }
.cs-badge-high     { background:rgba(244,63,94,.12);  color:#fb7185; border:1px solid rgba(244,63,94,.25); }

/* Sidebar brand */
.cs-sidebar-brand {
  text-align:center;
  padding:1rem 0 1.5rem;
  border-bottom:1px solid var(--glass-border);
  margin-bottom:1.2rem;
}
.cs-sidebar-brand .name {
  font-size:1.15rem;
  font-weight:800;
  background:linear-gradient(135deg,#818cf8,#06b6d4);
  -webkit-background-clip:text;
  -webkit-text-fill-color:transparent;
  background-clip:text;
  letter-spacing:.02em;
}
.cs-sidebar-brand .sub {
  font-size:.71rem;
  color:var(--txt3);
  margin-top:3px;
}

/* Snapshot / info notice */
.cs-notice {
  background:rgba(245,158,11,.06);
  border:1px solid rgba(245,158,11,.2);
  border-radius:var(--radius-sm);
  padding:.75rem 1.1rem;
  font-size:.84rem;
  color:#fbbf24;
  margin-bottom:1.4rem;
}

/* Download card */
.cs-dl-card {
  background:var(--glass);
  border:1px solid var(--glass-border);
  border-radius:var(--radius);
  padding:1.5rem 1.2rem;
  text-align:center;
  transition:border-color .2s,box-shadow .2s;
  backdrop-filter:blur(10px);
}
.cs-dl-card:hover {
  border-color:rgba(99,102,241,.35);
  box-shadow:0 0 18px rgba(99,102,241,.1);
}

/* Gradient text utility */
.grad-text {
  background:linear-gradient(135deg,#818cf8,#06b6d4);
  -webkit-background-clip:text;
  -webkit-text-fill-color:transparent;
  background-clip:text;
}

/* Stage row (processing) */
.cs-stage {
  background:var(--glass);
  border:1px solid var(--glass-border);
  border-radius:var(--radius-sm);
  padding:.6rem 1rem;
  margin-bottom:.35rem;
  font-size:.84rem;
  color:var(--txt2);
  backdrop-filter:blur(6px);
}

/* Setting card */
.cs-setting-card {
  background:var(--glass);
  border:1px solid var(--glass-border);
  border-radius:var(--radius);
  padding:1.2rem 1.4rem;
  margin-bottom:.8rem;
  backdrop-filter:blur(10px);
}
.cs-setting-card .title { font-size:.9rem; font-weight:700; color:var(--txt1); margin-bottom:.2rem; }
.cs-setting-card .desc  { font-size:.77rem; color:var(--txt3); margin-bottom:.7rem; }

/* Level rule cards */
.cs-level-card {
  border-radius:var(--radius);
  padding:1.1rem;
  text-align:center;
  backdrop-filter:blur(10px);
}
</style>
"""


def inject_css() -> None:
    """Inject global design system CSS + sidebar brand."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("""
        <div class="cs-sidebar-brand">
          <div style="font-size:2.2rem;margin-bottom:.3rem;">🛡️</div>
          <div class="name">CrowdShield AI</div>
          <div class="sub">Crowd Safety Monitoring</div>
        </div>
        """, unsafe_allow_html=True)
