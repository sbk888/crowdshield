"""
CrowdShield AI — Backend Detection Engine
==========================================
This module is the single source of truth for all YOLO-based
crowd detection logic. Both detect.py (CLI) and the Streamlit
dashboard import from here.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Optional

# cv2 and YOLO are imported lazily inside analyze_video()
# so that pages which only read JSON data never trigger an
# OpenCV import error on Streamlit Cloud.

# ────────────────────────────────────────────────────────────
# PATHS
# ────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "yolo11n.pt"
VIDEO_DIR  = BASE_DIR / "Videos"
OUTPUT_DIR = BASE_DIR / "output"

RESULT_VIDEO  = OUTPUT_DIR / "crowdshield_result.mp4"
REPORT_FILE   = OUTPUT_DIR / "crowd_report.txt"
TIMELINE_FILE = OUTPUT_DIR / "crowd_timeline.json"
SETTINGS_FILE = BASE_DIR / "settings.json"

# ────────────────────────────────────────────────────────────
# DEFAULT THRESHOLDS
# ────────────────────────────────────────────────────────────
DEFAULT_MODERATE_THRESHOLD  = 6
DEFAULT_HIGH_THRESHOLD      = 10
DEFAULT_ALERT_CLEAR_SECONDS = 1.0
PERSON_CLASS_ID             = 0
DETECTION_CONFIDENCE        = 0.25


# ────────────────────────────────────────────────────────────
# SETTINGS  (persisted to settings.json)
# ────────────────────────────────────────────────────────────

def load_settings() -> dict:
    """Load settings from settings.json, falling back to defaults."""
    defaults = {
        "moderate_threshold":  DEFAULT_MODERATE_THRESHOLD,
        "high_threshold":      DEFAULT_HIGH_THRESHOLD,
        "alert_clear_seconds": DEFAULT_ALERT_CLEAR_SECONDS,
    }
    if SETTINGS_FILE.exists():
        try:
            saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            defaults.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return defaults


def save_settings(settings: dict) -> None:
    """Persist settings to settings.json."""
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")


# ────────────────────────────────────────────────────────────
# CROWD LEVEL HELPERS
# ────────────────────────────────────────────────────────────

def get_crowd_level(
    count: int,
    moderate_threshold: int = DEFAULT_MODERATE_THRESHOLD,
    high_threshold: int = DEFAULT_HIGH_THRESHOLD,
) -> str:
    if count >= high_threshold:
        return "HIGH"
    if count >= moderate_threshold:
        return "MODERATE"
    return "SAFE"


def level_color_bgr(level: str) -> tuple[int, int, int]:
    return {"HIGH": (0, 0, 220), "MODERATE": (0, 200, 255), "SAFE": (0, 200, 60)}.get(level, (200, 200, 200))


# ────────────────────────────────────────────────────────────
# VIDEO ANNOTATION HELPERS
# ────────────────────────────────────────────────────────────

def _draw_text_with_shadow(
    frame,
    text: str,
    pos: tuple[int, int],
    scale: float,
    color: tuple[int, int, int],
    thickness: int = 2,
) -> None:
    import cv2  # noqa: PLC0415
    x, y = pos
    cv2.putText(frame, text, (x + 1, y + 1), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thickness + 3, cv2.LINE_AA)
    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)


def _draw_info_panel(frame, person_count: int, level: str, alert_active: bool, timestamp: float) -> None:
    import cv2  # noqa: PLC0415
    h, w = frame.shape[:2]
    panel_w, panel_h = min(380, w - 20), 160
    px, py = 12, 12

    # Semi-transparent dark background
    overlay = frame.copy()
    cv2.rectangle(overlay, (px, py), (px + panel_w, py + panel_h), (15, 15, 15), -1)
    cv2.addWeighted(overlay, 0.70, frame, 0.30, 0, frame)

    border_color = level_color_bgr(level)
    cv2.rectangle(frame, (px, py), (px + panel_w, py + panel_h), border_color, 2)

    _draw_text_with_shadow(frame, "CROWDSHIELD AI", (px + 14, py + 34), 0.85, (255, 255, 255))
    _draw_text_with_shadow(frame, f"PEOPLE : {person_count}", (px + 14, py + 68), 0.75, (220, 220, 220))
    _draw_text_with_shadow(frame, f"LEVEL  : {level}", (px + 14, py + 100), 0.75, border_color)
    ts = f"{int(timestamp // 60):02d}:{timestamp % 60:05.2f}"
    _draw_text_with_shadow(frame, f"TIME   : {ts}", (px + 14, py + 132), 0.65, (180, 180, 180))

    if alert_active:
        ax, ay = px, py + panel_h + 10
        av_w, av_h = panel_w, 36
        alert_overlay = frame.copy()
        cv2.rectangle(alert_overlay, (ax, ay), (ax + av_w, ay + av_h), (0, 0, 180), -1)
        cv2.addWeighted(alert_overlay, 0.75, frame, 0.25, 0, frame)
        cv2.rectangle(frame, (ax, ay), (ax + av_w, ay + av_h), (0, 0, 255), 2)
        _draw_text_with_shadow(frame, "! HIGH CROWD ALERT ACTIVE", (ax + 10, ay + 24), 0.62, (255, 255, 255))


# ────────────────────────────────────────────────────────────
# MAIN ANALYSIS FUNCTION
# ────────────────────────────────────────────────────────────

def analyze_video(
    input_path: Path | str,
    output_video_path: Path | str = RESULT_VIDEO,
    report_path: Path | str = REPORT_FILE,
    timeline_path: Path | str = TIMELINE_FILE,
    moderate_threshold: int = DEFAULT_MODERATE_THRESHOLD,
    high_threshold: int = DEFAULT_HIGH_THRESHOLD,
    alert_clear_seconds: float = DEFAULT_ALERT_CLEAR_SECONDS,
    progress_callback: Optional[Callable[[str, float], None]] = None,
) -> dict:
    """
    Run YOLO crowd detection on *input_path*.

    Parameters
    ----------
    progress_callback : optional callable(stage: str, fraction: float)
        Called with a stage description and 0-1 progress fraction.

    Returns
    -------
    dict
        Summary statistics + timeline list.

    Raises
    ------
    FileNotFoundError, RuntimeError  — on bad inputs or OpenCV failures.
    """
    import cv2  # noqa: PLC0415  (lazy import — keeps module load safe)
    from ultralytics import YOLO  # noqa: PLC0415

    input_path        = Path(input_path)
    output_video_path = Path(output_video_path)
    report_path       = Path(report_path)
    timeline_path     = Path(timeline_path)

    def _progress(stage: str, frac: float = 0.0) -> None:
        if progress_callback:
            progress_callback(stage, frac)
        print(f"[CrowdShield] {stage} ({frac*100:.0f}%)", flush=True)

    # ── Validate inputs ──────────────────────────────────────
    _progress("Validating input", 0.0)
    if not input_path.exists():
        raise FileNotFoundError(f"Input video not found: {input_path}")
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"YOLO model not found: {MODEL_PATH}")

    output_video_path.parent.mkdir(parents=True, exist_ok=True)

    # ── Open video ───────────────────────────────────────────
    _progress("Opening video", 0.05)
    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"OpenCV could not open the video: {input_path}")

    fps          = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width        = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height       = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if width <= 0 or height <= 0:
        cap.release()
        raise RuntimeError("Video has invalid dimensions — cannot process.")

    # ── Video writer ─────────────────────────────────────────
    writer = cv2.VideoWriter(
        str(output_video_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height),
    )
    if not writer.isOpened():
        cap.release()
        raise RuntimeError(f"Could not create output video: {output_video_path}")

    # ── Load YOLO model ──────────────────────────────────────
    _progress("Loading AI model", 0.08)
    model = YOLO(str(MODEL_PATH))
    _progress("AI model ready", 0.10)

    # ── Per-frame state ──────────────────────────────────────
    people_counts:  list[int] = []
    timeline:       list[dict] = []
    alerts:         list[dict] = []   # deduplicated HIGH alert events

    high_events         = 0
    in_high_event       = False
    high_alert_active   = False
    alert_start_time    = 0.0
    below_high_start    = None        # when crowd first dropped below HIGH
    alert_peak          = 0

    frame_index = 0

    # ── Process frames ───────────────────────────────────────
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            # YOLO inference
            result = model(frame, classes=[PERSON_CLASS_ID], conf=DETECTION_CONFIDENCE, verbose=False)[0]

            # Count and draw bounding boxes
            person_count = 0
            if result.boxes is not None:
                for box in result.boxes:
                    if int(box.cls[0]) == PERSON_CLASS_ID:
                        person_count += 1
                        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 220, 80), 2)

            timestamp = frame_index / fps
            level     = get_crowd_level(person_count, moderate_threshold, high_threshold)
            is_high   = (level == "HIGH")

            # ── Smart HIGH alert logic ───────────────────────
            if is_high:
                if not in_high_event:
                    # Brand-new HIGH event
                    high_events += 1
                    in_high_event      = True
                    high_alert_active  = True
                    alert_start_time   = timestamp
                    alert_peak         = person_count
                    below_high_start   = None
                    print(f"[CrowdShield] HIGH crowd at {timestamp:.2f}s ({person_count} people)", flush=True)
                else:
                    alert_peak = max(alert_peak, person_count)
                    below_high_start = None   # reset recovery timer
            else:
                if high_alert_active:
                    if below_high_start is None:
                        below_high_start = timestamp
                    elif (timestamp - below_high_start) >= alert_clear_seconds:
                        # Alert clears
                        alerts.append({
                            "event_number": high_events,
                            "start_time":   round(alert_start_time, 2),
                            "end_time":     round(below_high_start, 2),
                            "duration":     round(below_high_start - alert_start_time, 2),
                            "peak_people":  alert_peak,
                        })
                        high_alert_active = False
                        in_high_event     = False
                        below_high_start  = None
                        alert_peak        = 0

            # ── Draw overlay ─────────────────────────────────
            _draw_info_panel(frame, person_count, level, high_alert_active, timestamp)
            writer.write(frame)

            # ── Timeline entry ───────────────────────────────
            people_counts.append(person_count)
            timeline.append({
                "time":   round(timestamp, 3),
                "people": person_count,
                "level":  level,
            })

            frame_index += 1

            # Progress update every 25 frames
            if frame_index % 25 == 0 or frame_index == total_frames:
                frac = (0.10 + 0.80 * (frame_index / max(total_frames, 1)))
                _progress(f"Analyzing frame {frame_index}/{total_frames or '?'}", frac)

    finally:
        cap.release()
        writer.release()

    # Close any open HIGH event at end-of-video
    if high_alert_active and in_high_event:
        end_ts = frame_index / fps
        alerts.append({
            "event_number": high_events,
            "start_time":   round(alert_start_time, 2),
            "end_time":     round(end_ts, 2),
            "duration":     round(end_ts - alert_start_time, 2),
            "peak_people":  alert_peak,
        })

    # ── Summary statistics ───────────────────────────────────
    _progress("Generating report", 0.92)
    n = len(people_counts)
    avg_people   = round(sum(people_counts) / n, 2) if n else 0
    max_people   = max(people_counts, default=0)
    min_people   = min(people_counts, default=0)
    high_frames  = sum(1 for c in people_counts if c >= high_threshold)
    high_duration = round(high_frames / fps, 2) if fps else 0
    duration      = round(frame_index / fps, 2) if fps else 0

    summary = {
        "video":           str(input_path.name),
        "duration":        duration,
        "frames_processed": frame_index,
        "fps":             round(fps, 2),
        "average_people":  avg_people,
        "maximum_people":  max_people,
        "minimum_people":  min_people,
        "high_events":     high_events,
        "high_duration":   high_duration,
        "alerts":          alerts,
        "timeline":        timeline,
        # settings echoed in output so dashboard can read them
        "thresholds": {
            "moderate": moderate_threshold,
            "high":     high_threshold,
            "alert_clear_seconds": alert_clear_seconds,
        },
    }

    # ── Write timeline JSON ──────────────────────────────────
    timeline_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # ── Write text report ────────────────────────────────────
    report_lines = [
        "========================================",
        "        CROWDSHIELD AI REPORT",
        "========================================",
        "",
        f"Input video  : {input_path.name}",
        f"Duration     : {duration:.2f} seconds",
        f"Frames       : {frame_index}",
        f"FPS          : {fps:.2f}",
        "",
        "── Crowd Statistics ────────────────────",
        f"Average people : {avg_people:.2f}",
        f"Maximum people : {max_people}",
        f"Minimum people : {min_people}",
        "",
        "── HIGH Crowd Alerts ───────────────────",
        f"HIGH crowd events    : {high_events}",
        f"HIGH crowd duration  : {high_duration:.2f} seconds",
        "",
        "── Alert Details ───────────────────────",
    ]
    for a in alerts:
        start = f"{int(a['start_time']//60):02d}:{a['start_time']%60:05.2f}"
        end   = f"{int(a['end_time']//60):02d}:{a['end_time']%60:05.2f}"
        report_lines.append(
            f"  Alert #{a['event_number']:02d}  {start} → {end}  "
            f"({a['duration']:.2f}s)  Peak: {a['peak_people']} people"
        )
    report_lines += [
        "",
        "── Crowd Level Rules ───────────────────",
        f"  SAFE     : 0 – {moderate_threshold - 1} people",
        f"  MODERATE : {moderate_threshold} – {high_threshold - 1} people",
        f"  HIGH     : {high_threshold}+ people",
        "",
        "── Smart Alert ─────────────────────────",
        f"  A HIGH alert clears only after the crowd",
        f"  stays below {high_threshold} for {alert_clear_seconds:.1f} second(s).",
        "",
        "========================================",
        "        CROWDSHIELD AI",
        "========================================",
    ]
    report_path.write_text("\n".join(report_lines), encoding="utf-8")

    _progress("Analysis complete", 1.0)
    return summary


# ────────────────────────────────────────────────────────────
# DATA LOADERS  (used by dashboard pages)
# ────────────────────────────────────────────────────────────

def load_timeline(path: Path | str = TIMELINE_FILE) -> Optional[dict]:
    """Return parsed timeline dict or None if unavailable."""
    path = Path(path)
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def load_report(path: Path | str = REPORT_FILE) -> Optional[str]:
    """Return report text or None if unavailable."""
    path = Path(path)
    if not path.exists():
        return None
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def results_exist() -> bool:
    """True if all three output files are present."""
    return RESULT_VIDEO.exists() and REPORT_FILE.exists() and TIMELINE_FILE.exists()
