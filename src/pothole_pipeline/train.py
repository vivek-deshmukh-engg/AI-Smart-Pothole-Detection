"""Train a YOLO detector using a user-supplied labelled dataset."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Train a YOLO pothole detector.")
    parser.add_argument("--data", required=True, type=Path, help="YOLO dataset YAML")
    parser.add_argument("--model", default="yolo11n.pt", help="Pretrained model checkpoint or model YAML")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default=None, help="Ultralytics device, e.g. cpu, 0")
    parser.add_argument("--project", default="runs/pothole")
    parser.add_argument("--name", default="baseline")
    args = parser.parse_args()

    if args.epochs < 1 or args.imgsz < 32 or args.batch < 1:
        print("error: epochs, batch must be positive and imgsz must be >= 32", file=sys.stderr)
        return 2
    if not args.data.is_file():
        print(f"error: dataset YAML not found: {args.data}", file=sys.stderr)
        return 2

    try:
        from ultralytics import YOLO
    except ImportError:
        print("error: install optional AI dependencies with: pip install -e '.[ai]'", file=sys.stderr)
        return 2

    model = YOLO(args.model)
    train_args = {
        "data": str(args.data),
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "project": args.project,
        "name": args.name,
    }
    if args.device is not None:
        train_args["device"] = args.device
    model.train(**train_args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
