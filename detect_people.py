from ultralytics import YOLO
import cv2
from pathlib import Path
import json


# ============================================================
# CROWDSHIELD AI
# FINAL DETECTION ENGINE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

VIDEO_PATH = BASE_DIR / "videos" / "crowd.mp4"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_PATH = OUTPUT_DIR / "crowdshield_result.mp4"
REPORT_PATH = OUTPUT_DIR / "crowd_report.txt"
TIMELINE_PATH = OUTPUT_DIR / "crowd_timeline.json"

MODEL_PATH = BASE_DIR / "yolo11n.pt"

PERSON_CLASS_ID = 0

# Detection confidence
CONFIDENCE = 0.25

# Crowd thresholds
MODERATE_THRESHOLD = 6
HIGH_THRESHOLD = 10

# Smart alert:
# HIGH alert remains active until crowd stays below HIGH
# threshold for this many seconds.
ALERT_CLEAR_SECONDS = 1.0


# ============================================================
# CROWD STATUS
# ============================================================

def get_crowd_status(person_count):

    if person_count >= HIGH_THRESHOLD:
        return "HIGH", "WARNING", (0, 0, 255)

    if person_count >= MODERATE_THRESHOLD:
        return "MODERATE", "CAUTION", (0, 255, 255)

    return "SAFE", "NORMAL", (0, 255, 0)


# ============================================================
# DRAW TEXT
# ============================================================

def draw_label(
    frame,
    text,
    position,
    font_scale,
    color,
    thickness=2
):

    # Dark outline
    cv2.putText(
        frame,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale,
        (0, 0, 0),
        thickness + 3,
        cv2.LINE_AA
    )

    # Main text
    cv2.putText(
        frame,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale,
        color,
        thickness,
        cv2.LINE_AA
    )


# ============================================================
# START
# ============================================================

print()
print("Loading YOLO...")

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"YOLO model not found: {MODEL_PATH}"
    )

model = YOLO(str(MODEL_PATH))

print("YOLO loaded successfully!")
print()
print("========================================")
print("       CROWDSHIELD AI PROCESSING")
print("========================================")
print(f"Input : {VIDEO_PATH.relative_to(BASE_DIR)}")
print(f"Output: {OUTPUT_PATH.relative_to(BASE_DIR)}")
print("========================================")
print()


# ============================================================
# CHECK INPUT
# ============================================================

if not VIDEO_PATH.exists():

    raise FileNotFoundError(
        f"Input video not found: {VIDEO_PATH}"
    )


# ============================================================
# PREPARE OUTPUT
# ============================================================

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# OPEN VIDEO
# ============================================================

video = cv2.VideoCapture(
    str(VIDEO_PATH)
)

if not video.isOpened():

    raise RuntimeError(
        f"Could not open input video: {VIDEO_PATH}"
    )


fps = video.get(
    cv2.CAP_PROP_FPS
)

if fps <= 0:
    fps = 25.0


frame_width = int(
    video.get(cv2.CAP_PROP_FRAME_WIDTH)
)

frame_height = int(
    video.get(cv2.CAP_PROP_FRAME_HEIGHT)
)

total_frames_source = int(
    video.get(cv2.CAP_PROP_FRAME_COUNT)
)


# ============================================================
# VIDEO WRITER
# ============================================================

writer = cv2.VideoWriter(
    str(OUTPUT_PATH),
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (frame_width, frame_height)
)

if not writer.isOpened():

    video.release()

    raise RuntimeError(
        f"Could not create output video: {OUTPUT_PATH}"
    )


# ============================================================
# ANALYTICS VARIABLES
# ============================================================

total_people = 0
total_frames = 0

max_people = 0

high_events = 0
high_frames = 0

was_high = False

# Used by smart alert system
high_alert_active = False
below_high_start_time = None

timeline = []


# ============================================================
# PROCESS VIDEO
# ============================================================

while True:

    ret, frame = video.read()

    if not ret:
        break


    # --------------------------------------------------------
    # YOLO
    # --------------------------------------------------------

    results = model(
        frame,
        conf=CONFIDENCE,
        verbose=False
    )


    person_count = 0

    annotated = frame.copy()


    # --------------------------------------------------------
    # DETECT PEOPLE
    # --------------------------------------------------------

    for box in results[0].boxes:

        class_id = int(
            box.cls[0]
        )

        if class_id == PERSON_CLASS_ID:

            person_count += 1

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0].tolist()
            )

            cv2.rectangle(
                annotated,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                3
            )


    # --------------------------------------------------------
    # CROWD STATUS
    # --------------------------------------------------------

    crowd_level, status, status_color = get_crowd_status(
        person_count
    )


    # --------------------------------------------------------
    # BASIC ANALYTICS
    # --------------------------------------------------------

    total_people += person_count

    total_frames += 1

    max_people = max(
        max_people,
        person_count
    )


    # --------------------------------------------------------
    # TIME
    # --------------------------------------------------------

    current_time = total_frames / fps


    # --------------------------------------------------------
    # HIGH CROWD TRACKING
    # --------------------------------------------------------

    is_high = (
        person_count >= HIGH_THRESHOLD
    )


    if is_high:

        high_frames += 1

        # New HIGH event
        if not was_high:

            high_events += 1

            print(
                f"WARNING: HIGH CROWD detected "
                f"({person_count} people)"
            )

        was_high = True

        high_alert_active = True

        below_high_start_time = None


    else:

        # Crowd has dropped below HIGH.
        # Do not immediately clear the alert.
        if high_alert_active:

            if below_high_start_time is None:

                below_high_start_time = current_time

            elif (
                current_time - below_high_start_time
                >= ALERT_CLEAR_SECONDS
            ):

                high_alert_active = False

                was_high = False

                below_high_start_time = None

        else:

            was_high = False


    # --------------------------------------------------------
    # INFORMATION PANEL
    # --------------------------------------------------------

    overlay = annotated.copy()

    panel_right = min(
        frame_width - 20,
        560
    )

    cv2.rectangle(
        overlay,
        (16, 16),
        (panel_right, 205),
        (20, 20, 20),
        -1
    )

    cv2.addWeighted(
        overlay,
        0.72,
        annotated,
        0.28,
        0,
        annotated
    )

    cv2.rectangle(
        annotated,
        (16, 16),
        (panel_right, 205),
        status_color,
        2
    )


    # --------------------------------------------------------
    # PANEL TEXT
    # --------------------------------------------------------

    draw_label(
        annotated,
        "CROWDSHIELD AI",
        (32, 55),
        1.05,
        (255, 255, 255),
        2
    )

    draw_label(
        annotated,
        f"PEOPLE: {person_count}",
        (32, 95),
        0.9,
        (255, 255, 255),
        2
    )

    draw_label(
        annotated,
        f"CROWD LEVEL: {crowd_level}",
        (32, 135),
        0.82,
        status_color,
        2
    )

    draw_label(
        annotated,
        f"STATUS: {status}",
        (32, 175),
        0.82,
        status_color,
        2
    )


    # --------------------------------------------------------
    # SMART WARNING
    # --------------------------------------------------------

    if high_alert_active:

        draw_label(
            annotated,
            "WARNING: HIGH CROWD",
            (32, 235),
            0.9,
            (0, 0, 255),
            2
        )


    # --------------------------------------------------------
    # SAVE FRAME
    # --------------------------------------------------------

    writer.write(
        annotated
    )


    # --------------------------------------------------------
    # TIMELINE DATA
    # --------------------------------------------------------

    timeline.append(
        {
            "time": round(
                current_time,
                2
            ),
            "people": person_count,
            "level": crowd_level,
            "status": status
        }
    )


# ============================================================
# RELEASE VIDEO
# ============================================================

video.release()
writer.release()


# ============================================================
# FINAL STATISTICS
# ============================================================

if total_frames > 0:

    average_people = (
        total_people / total_frames
    )

else:

    average_people = 0


duration = (
    total_frames / fps
    if fps > 0
    else 0
)


high_time = (
    high_frames / fps
    if fps > 0
    else 0
)


# ============================================================
# SAVE TIMELINE JSON
# ============================================================

timeline_data = {

    "video": str(
        VIDEO_PATH.relative_to(BASE_DIR)
    ),

    "duration": round(
        duration,
        2
    ),

    "frames": total_frames,

    "fps": round(
        fps,
        2
    ),

    "average_people": round(
        average_people,
        2
    ),

    "maximum_people": max_people,

    "high_events": high_events,

    "high_time": round(
        high_time,
        2
    ),

    "timeline": timeline
}


with open(
    TIMELINE_PATH,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        timeline_data,
        file,
        indent=2
    )


# ============================================================
# CREATE REPORT
# ============================================================

report = f"""
========================================
        CROWDSHIELD AI REPORT
========================================

INPUT VIDEO
{VIDEO_PATH.relative_to(BASE_DIR)}

----------------------------------------

VIDEO STATISTICS

Duration:
{duration:.2f} seconds

Frames processed:
{total_frames}

FPS:
{fps:.2f}

----------------------------------------

CROWD STATISTICS

Average people detected:
{average_people:.2f}

Maximum people detected:
{max_people}

----------------------------------------

HIGH CROWD ALERTS

HIGH crowd events:
{high_events}

Time spent in HIGH crowd:
{high_time:.2f} seconds

----------------------------------------

CROWD LEVEL RULES

SAFE:
0 - 5 people

MODERATE:
6 - 9 people

HIGH:
10+ people

----------------------------------------

SMART ALERT

An active HIGH alert ends only after
the crowd stays below 10 people for
{ALERT_CLEAR_SECONDS:.1f} second(s).

----------------------------------------

TIMELINE DATA:
{TIMELINE_PATH.relative_to(BASE_DIR)}

----------------------------------------

Video saved to:
{OUTPUT_PATH.relative_to(BASE_DIR)}

Report saved to:
{REPORT_PATH.relative_to(BASE_DIR)}

Timeline saved to:
{TIMELINE_PATH.relative_to(BASE_DIR)}

========================================
        CROWDSHIELD AI
========================================
"""


with open(
    REPORT_PATH,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        report
    )


# ============================================================
# TERMINAL REPORT
# ============================================================

print()
print("========================================")
print("        CROWDSHIELD AI REPORT")
print("========================================")
print()
print("INPUT VIDEO")
print(VIDEO_PATH.relative_to(BASE_DIR))
print()
print("----------------------------------------")
print()
print("VIDEO STATISTICS")
print()
print("Duration:")
print(f"{duration:.2f} seconds")
print()
print("Frames processed:")
print(total_frames)
print()
print("----------------------------------------")
print()
print("CROWD STATISTICS")
print()
print("Average people detected:")
print(f"{average_people:.2f}")
print()
print("Maximum people detected:")
print(max_people)
print()
print("----------------------------------------")
print()
print("HIGH CROWD ALERTS")
print()
print("HIGH crowd events:")
print(high_events)
print()
print("Time spent in HIGH crowd:")
print(f"{high_time:.2f} seconds")
print()
print("----------------------------------------")
print()
print("CROWD LEVEL RULES")
print()
print("SAFE:")
print("0 - 5 people")
print()
print("MODERATE:")
print("6 - 9 people")
print()
print("HIGH:")
print("10+ people")
print()
print("----------------------------------------")
print()
print("SMART ALERT")
print()
print(
    "An active HIGH alert ends only after"
)
print(
    "the crowd stays below 10 people for"
)
print(
    f"{ALERT_CLEAR_SECONDS:.1f} second(s)."
)
print()
print("========================================")
print("        CROWDSHIELD AI")
print("========================================")
print()
print(
    f"Video saved to: {OUTPUT_PATH.relative_to(BASE_DIR)}"
)
print(
    f"Report saved to: {REPORT_PATH.relative_to(BASE_DIR)}"
)
print(
    f"Timeline saved to: {TIMELINE_PATH.relative_to(BASE_DIR)}"
)
print()
print("CrowdShield processing complete!")