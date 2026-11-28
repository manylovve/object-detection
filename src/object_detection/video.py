from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Protocol

import cv2
import numpy as np

from .detection import Frame
from .geometry import Box
from .tracking import CentroidTracker, Track


class Detector(Protocol):
    def detect(self, gray: Frame) -> list[Box]: ...


def annotate(frame: Frame, tracks: list[Track]) -> None:
    color = (0, 255, 0)
    for track in tracks:
        x1, y1, x2, y2 = track.box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        if len(track.trail) > 1:
            points = np.asarray(track.trail, dtype=np.int32)
            cv2.polylines(frame, [points], False, color, 2)
        cv2.putText(
            frame, str(track.id), (x1, max(15, y1 - 5)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA,
        )


def process_video(
    source: Path,
    detector: Detector,
    tracker: CentroidTracker,
    output: Path | None = None,
    preview: bool = False,
) -> int:
    if not source.is_file():
        raise ValueError(f"Input video does not exist: {source}")
    if output is None:
        return _process_frames(source, detector, tracker, None, preview)
    if source.resolve() == output.resolve():
        raise ValueError("Input and output must be different files.")
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output filename must end in .mp4.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary_dir:
        temporary_output = Path(temporary_dir) / "annotated.mp4"
        count = _process_frames(source, detector, tracker, temporary_output, preview)
        if not temporary_output.is_file() or not temporary_output.stat().st_size:
            raise ValueError(f"Could not write output video: {output}")
        temporary_output.replace(output)
    return count


def _process_frames(
    source: Path,
    detector: Detector,
    tracker: CentroidTracker,
    output: Path | None,
    preview: bool,
) -> int:
    capture = cv2.VideoCapture(str(source))
    writer = None
    frame_count = 0
    window_opened = False
    title = "Object Detection"
    try:
        if not capture.isOpened():
            raise ValueError(f"Could not open input video: {source}")
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not isfinite(fps) or fps <= 0:
            fps = 25
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            if output is not None and writer is None:
                height, width = frame.shape[:2]
                writer = cv2.VideoWriter(
                    str(output), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height),
                )
                if not writer.isOpened():
                    raise ValueError("Could not open the MP4 video writer.")

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            annotate(frame, tracker.update(detector.detect(gray)))
            if writer is not None:
                writer.write(frame)
            frame_count += 1
            if preview:
                cv2.imshow(title, cv2.resize(frame, (800, 600)))
                window_opened = True
                key = cv2.waitKey(max(1, round(1000 / fps))) & 0xFF
                if key in (ord("q"), 27):
                    break
                if cv2.getWindowProperty(title, cv2.WND_PROP_VISIBLE) < 1:
                    break
        if not frame_count:
            raise ValueError(f"Could not read any frames from: {source}")
        return frame_count
    finally:
        capture.release()
        if writer is not None:
            writer.release()
        if window_opened:
            cv2.destroyAllWindows()
