"""Run the original demo from a source checkout after installing the project."""

import sys
from pathlib import Path

from object_detection.cli import main


if __name__ == "__main__":
    sample = Path(__file__).resolve().parent / "examples" / "videos" / "100.mp4"
    raise SystemExit(main(sys.argv[1:] or [str(sample), "--preview"]))
