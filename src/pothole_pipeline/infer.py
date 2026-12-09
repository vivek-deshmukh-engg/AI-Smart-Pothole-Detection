"""Run inference on images or videos with a trained YOLO weights file."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Run pothole detector inference.")
    parser.add_argument("--weights", required=True, type=Path, help="Trained best.pt weights")
    parser.add_argument("--source", required=True, help="Image, video or directory path")
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--project", default="runs/pothole")
    parser.add_argument("--name", default="inference")
    parser.add_argument("--device", default=None)
    args = parser.parse_args()

    if not args.weights.is_file():
        print(f"error: weights file not found: {args.weights}", file=sys.stderr)
        return 2
    if not 0.0 < args.conf < 1.0:
        print("error: confidence threshold must be between 0 and 1", file=sys.stderr)
        return 2
    try:
        from ultralytics import YOLO
    except ImportError:
        print("error: install optional AI dependencies with: pip install -e '.[ai]'", file=sys.stderr)
        return 2

    model = YOLO(str(args.weights))
    options = {
        "source": args.source,
        "conf": args.conf,
        "imgsz": args.imgsz,
        "save": True,
        "save_txt": True,
        "project": args.project,
        "name": args.name,
    }
    if args.device is not None:
        options["device"] = args.device
    model.predict(**options)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
