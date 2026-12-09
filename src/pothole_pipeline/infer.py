"""Run YOLO inference and export detections to a CSV for GPS association."""

from __future__ import annotations

import argparse
import csv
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
    parser.add_argument("--detections-csv", type=Path, default=Path("detections.csv"))
    args = parser.parse_args()

    if not args.weights.is_file():
        print(f"error: weights file not found: {args.weights}", file=sys.stderr)
        return 2
    if not 0.0 < args.conf < 1.0 or args.imgsz < 32:
        print("error: confidence must be in (0, 1) and imgsz must be >= 32", file=sys.stderr)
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
        "project": args.project,
        "name": args.name,
        "verbose": False,
    }
    if args.device is not None:
        options["device"] = args.device

    results = model.predict(**options)
    fields = ["image_name", "class_id", "class_name", "confidence", "x1", "y1", "x2", "y2"]
    rows = []
    for result in results:
        if result.boxes is None:
            continue
        xyxy = result.boxes.xyxy.cpu().tolist()
        confidences = result.boxes.conf.cpu().tolist()
        class_ids = result.boxes.cls.cpu().tolist()
        for box, confidence, class_value in zip(xyxy, confidences, class_ids):
            class_id = int(class_value)
            rows.append({
                "image_name": Path(result.path).name,
                "class_id": class_id,
                "class_name": result.names.get(class_id, str(class_id)),
                "confidence": f"{float(confidence):.6f}",
                "x1": f"{box[0]:.2f}",
                "y1": f"{box[1]:.2f}",
                "x2": f"{box[2]:.2f}",
                "y2": f"{box[3]:.2f}",
            })

    args.detections_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.detections_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Detections exported: {len(rows)}")
    print(f"Detection CSV: {args.detections_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
