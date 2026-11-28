# Object Detection and Tracking in Video

This Python project uses OpenCV to detect moving regions in recorded video. It draws a bounding box, a track ID, and the recent path of each tracked region. It works best with a fixed camera and uses motion to find objects.

## Installation

Requires Python 3.10 or later. Run these commands from the repository root.

```bash
python -m venv .venv
```

Activate the environment in PowerShell with `& .\.venv\Scripts\Activate.ps1` or on macOS and Linux with `source .venv/bin/activate`, then install the project.

```bash
python -m pip install -e .
```

## Usage

Save an annotated copy of an included video.

```bash
python -m object_detection examples/videos/100.mp4 --output output/100-tracked.mp4
```

Use `--preview` to open a playback window. Press **Esc** or **Q** to stop. You can combine `--preview` and `--output` to save the frames processed up to that point. `python main.py` opens the original demo clip in preview mode.

```bash
python -m object_detection examples/videos/101.mp4 --method background --min-area 120 --preview
python -m object_detection --help
```

| Option | Effect |
| --- | --- |
| `--method frame` | Compares consecutive frames and extracts contours from the motion mask. This is the default. |
| `--method background` | Compares each frame with the average of the five preceding frames, then samples the motion mask on a grid. |
| `--min-area` | Sets the minimum detection area in square pixels. Defaults to 300 for `frame` and 100 for `background`. |
| `--max-distance` | Sets the maximum distance for matching centers between frames. Defaults to 60 pixels. |

MP4 output uses the input frame rate when available and contains video only. A successful run replaces an existing file at the specified output path. Preview requires a desktop session. Camera movement, overlapping objects, and fast motion can cause lost tracks or reassigned IDs.

## Repository layout

```text
examples/videos/       Original example clips
src/object_detection/
  cli.py               Command-line arguments
  detection.py         Motion detection methods
  geometry.py          Bounding box operations
  tracking.py          Object matching and trajectory history
  video.py             Video input, annotation, preview, and export
tests/                 Tracking regression tests
main.py                Demo launcher
pyproject.toml         Package metadata and dependencies
```

Run the regression tests with `python -m unittest discover -s tests`.
