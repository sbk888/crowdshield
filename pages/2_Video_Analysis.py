"""CrowdShield AI — Page 2: Video Analysis"""
from __future__ import annotations
import sys
from pathlib import Path
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_ui import inject_css
from backend import (
    analyze_video, load_timeline, load_settings,
    VIDEO_DIR, RESULT_VIDEO, REPORT_FILE, TIMELINE_FILE,
)

st.set_page_config(page_title="Video Analysis · CrowdShield AI", page_icon="🎬", layout="wide")
inject_css()

UPLOAD_DIR   = VIDEO_DIR
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILES = (RESULT_VIDEO, REPORT_FILE, TIMELINE_FILE)

st.markdown('<div class="cs-hero"><h1>🎬 Video Analysis</h1><p>Upload a video and run YOLO crowd detection — supports MP4, AVI, MOV, MKV</p></div>', unsafe_allow_html=True)

# ── Upload ───────────────────────────────────────────────────
st.markdown("## Upload Video")
uploaded = st.file_uploader("Supported formats: MP4, AVI, MOV, MKV", type=["mp4","avi","mov","mkv"])

def save_upload(f) -> Path:
    sig = (f.name, f.size, f.file_id)
    if st.session_state.get("_va_sig") == sig:
        return st.session_state["_va_path"]
    safe_name = "uploaded_video" + Path(f.name).suffix.lower()
    dest = UPLOAD_DIR / safe_name
    tmp  = dest.with_suffix(".uploading")
    tmp.write_bytes(f.getbuffer())
    tmp.replace(dest)
    st.session_state["_va_sig"]  = sig
    st.session_state["_va_path"] = dest
    st.session_state["_va_done"] = False
    return dest

if uploaded is None:
    st.info("Upload a video above to get started.")
    data = load_timeline()
    if data:
        st.divider()
        st.markdown("## Previous Analysis Results")
        st.caption(f"Video: {data.get('video','–')} · {data.get('duration',0):.2f}s · {data.get('frames_processed',0)} frames")
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Avg People",  f'{data.get("average_people",0):.1f}')
        c2.metric("Max People",  data.get("maximum_people",0))
        c3.metric("HIGH Events", data.get("high_events",0))
        c4.metric("HIGH Duration", f'{data.get("high_duration",0):.1f}s')
    st.stop()

try:
    saved_path = save_upload(uploaded)
except OSError as e:
    st.error(f"Could not save uploaded video: {e}")
    st.stop()

# ── Validate with OpenCV ─────────────────────────────────────
try:
    import cv2
except ImportError:
    st.error("OpenCV is not available on this server. Video validation skipped.")
    cv2 = None  # type: ignore
if cv2 is not None:
    cap = cv2.VideoCapture(str(saved_path))
    if not cap.isOpened():
        st.error("The uploaded file could not be opened as a valid video. Please try a different file.")
        cap.release()
        st.stop()
    fps_check = cap.get(cv2.CAP_PROP_FPS)
    fc_check  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w_check   = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h_check   = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
else:
    fps_check, fc_check, w_check, h_check = 0.0, 0, 0, 0

col_info, col_thumb = st.columns([2,1])
with col_info:
    st.success(f"**{uploaded.name}** ready for analysis")
    st.markdown(f"""
    <div class="cs-card">
      <strong>Video Properties</strong><br>
      <span style="color:#64748b;font-size:.85rem;">
        {w_check} × {h_check} &nbsp;·&nbsp; {fps_check:.1f} fps &nbsp;·&nbsp;
        {fc_check} frames &nbsp;·&nbsp; {uploaded.size/1024/1024:.2f} MB
      </span>
    </div>""", unsafe_allow_html=True)
with col_thumb:
    st.video(saved_path.read_bytes())

settings = load_settings()
st.divider()
run_col, _ = st.columns([1,2])
with run_col:
    run = st.button("▶ Analyze Video", type="primary", use_container_width=True)

if run:
    for p in OUTPUT_FILES:
        if p.exists():
            try: p.unlink()
            except OSError: pass

    stage_ph  = st.empty()
    bar       = st.progress(0)
    log_lines: list[str] = []

    def on_progress(stage: str, frac: float) -> None:
        stage_ph.markdown(f'<div class="cs-stage">⚙️ &nbsp;<strong style="color:#f8fafc;">{stage}</strong></div>', unsafe_allow_html=True)
        bar.progress(min(frac, 1.0))
        log_lines.append(stage)

    out_video = RESULT_VIDEO.parent / "crowdshield_result.mp4"
    try:
        analyze_video(
            input_path=saved_path, output_video_path=out_video,
            report_path=REPORT_FILE, timeline_path=TIMELINE_FILE,
            moderate_threshold=settings["moderate_threshold"],
            high_threshold=settings["high_threshold"],
            alert_clear_seconds=settings["alert_clear_seconds"],
            progress_callback=on_progress,
        )
        bar.progress(1.0)
        stage_ph.empty()
        st.session_state["_va_done"] = True
        st.success("Analysis complete!")
    except (FileNotFoundError, RuntimeError) as e:
        bar.empty(); stage_ph.empty()
        st.error(f"Analysis failed: {e}")
        st.stop()
    except Exception as e:
        bar.empty(); stage_ph.empty()
        st.error(f"Unexpected error: {e}")
        import traceback; st.code(traceback.format_exc())
        st.stop()

    with st.expander("Analysis Log"):
        st.code("\n".join(log_lines), language="text")

show_results = st.session_state.get("_va_done") or all(p.exists() for p in OUTPUT_FILES)
if show_results:
    data = load_timeline()
    if data is None:
        st.warning("Output files exist but could not be read.")
        st.stop()

    st.divider()
    st.markdown("## Results")
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("Avg People",    f'{data.get("average_people",0):.1f}')
    c2.metric("Max People",    data.get("maximum_people",0))
    c3.metric("Min People",    data.get("minimum_people",0))
    c4.metric("HIGH Events",   data.get("high_events",0))
    c5.metric("HIGH Duration", f'{data.get("high_duration",0):.1f}s')

    vcol, rcol = st.columns([1,1], gap="large")
    with vcol:
        st.markdown("## Processed Video")
        if RESULT_VIDEO.exists():
            st.video(RESULT_VIDEO.read_bytes())
        else:
            st.warning("Processed video not found.")

    with rcol:
        st.markdown("## People Count Timeline")
        timeline = data.get("timeline", [])
        if timeline:
            import pandas as pd
            df = pd.DataFrame(timeline)
            st.line_chart(df.set_index("time")["people"], height=280, use_container_width=True)

        st.markdown("## Downloads")
        dl1,dl2,dl3 = st.columns(3)
        with dl1:
            if RESULT_VIDEO.exists():
                st.download_button("📥 Video", RESULT_VIDEO.read_bytes(), "crowdshield_result.mp4", "video/mp4", use_container_width=True)
        with dl2:
            if REPORT_FILE.exists():
                st.download_button("📄 Report", REPORT_FILE.read_bytes(), "crowd_report.txt", "text/plain", use_container_width=True)
        with dl3:
            if TIMELINE_FILE.exists():
                st.download_button("📊 JSON", TIMELINE_FILE.read_bytes(), "crowd_timeline.json", "application/json", use_container_width=True)
