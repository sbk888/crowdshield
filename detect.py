"""
CrowdShield AI — CLI entry point.
Run:  python detect.py
"""

from __future__ import annotations

from backend import (
    VIDEO_DIR, RESULT_VIDEO, REPORT_FILE, TIMELINE_FILE,
    analyze_video, load_settings,
)

INPUT_VIDEO = VIDEO_DIR / "crowd.mp4"


def main() -> None:
    settings = load_settings()
    analyze_video(
        input_path=INPUT_VIDEO,
        output_video_path=RESULT_VIDEO,
        report_path=REPORT_FILE,
        timeline_path=TIMELINE_FILE,
        moderate_threshold=settings["moderate_threshold"],
        high_threshold=settings["high_threshold"],
        alert_clear_seconds=settings["alert_clear_seconds"],
    )
    print("\nAll output files written to the output/ directory.")
    print("  crowdshield_result.mp4")
    print("  crowd_report.txt")
    print("  crowd_timeline.json")


if __name__ == "__main__":
    main()
