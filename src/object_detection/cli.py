import argparse
import sys
from pathlib import Path

import cv2

from .detection import BackgroundDifference, FrameDifference
from .tracking import CentroidTracker
from .video import process_video


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Detect and track motion in a video file.")
    parser.add_argument("input", type=Path, help="path to the source video")
    parser.add_argument("-o", "--output", type=Path, help="save annotated video to an MP4 file")
    parser.add_argument("--preview", action="store_true", help="show the video in a window")
    parser.add_argument("--method", choices=("frame", "background"), default="frame",
                        help="motion detection method (default: frame)")
    parser.add_argument("--min-area", type=int, help="minimum detection area in pixels squared")
    parser.add_argument("--max-distance", type=int, default=60,
                        help="maximum distance between matched centers in pixels (default: 60)")
    args = parser.parse_args(argv)
    if not args.preview and args.output is None:
        parser.error("choose --output, --preview, or both")
    if args.min_area is not None and args.min_area <= 0:
        parser.error("--min-area must be positive")
    if args.max_distance <= 0:
        parser.error("--max-distance must be positive")

    if args.method == "background":
        detector = BackgroundDifference(args.min_area or 100)
    else:
        detector = FrameDifference(args.min_area or 300)
    try:
        count = process_video(args.input, detector, CentroidTracker(args.max_distance),
                              args.output, args.preview)
    except (OSError, ValueError, cv2.error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Processed {count} frames.")
    if args.output is not None:
        print(f"Saved to {args.output}")
    return 0
