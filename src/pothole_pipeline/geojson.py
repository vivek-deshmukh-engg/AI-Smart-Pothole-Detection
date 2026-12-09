"""Join image detections with image-matched GPS records and export GeoJSON."""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import sys


def _valid_coordinate(latitude: float, longitude: float) -> bool:
    return math.isfinite(latitude) and math.isfinite(longitude) and -90 <= latitude <= 90 and -180 <= longitude <= 180


def build_features(detections: list[dict[str, str]], gps_rows: list[dict[str, str]], min_confidence: float = 0.25):
    gps_by_image = {row["image_name"]: row for row in gps_rows if row.get("image_name")}
    features = []
    skipped = 0
    for detection in detections:
        try:
            confidence = float(detection["confidence"])
            if confidence < min_confidence:
                continue
            gps = gps_by_image.get(detection.get("image_name", ""))
            if gps is None or gps.get("gps_valid", "").strip().lower() not in {"1", "true", "yes"}:
                skipped += 1
                continue
            latitude = float(gps["latitude"])
            longitude = float(gps["longitude"])
            if not _valid_coordinate(latitude, longitude):
                skipped += 1
                continue
        except (KeyError, ValueError, TypeError):
            skipped += 1
            continue

        properties = {
            "image_name": detection.get("image_name", ""),
            "timestamp": gps.get("timestamp", ""),
            "class_id": detection.get("class_id", ""),
            "class_name": detection.get("class_name", "pothole"),
            "confidence": confidence,
            "review_status": "pending",
        }
        for field in ("x1", "y1", "x2", "y2"):
            if detection.get(field, ""):
                try:
                    properties[field] = float(detection[field])
                except ValueError:
                    properties[field] = detection[field]
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [longitude, latitude]},
            "properties": properties,
        })
    return features, skipped


def main() -> int:
    parser = argparse.ArgumentParser(description="Export image detections with valid GPS matches as GeoJSON.")
    parser.add_argument("--detections", required=True, type=Path)
    parser.add_argument("--gps", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path("pothole_reports.geojson"))
    parser.add_argument("--min-confidence", type=float, default=0.25)
    args = parser.parse_args()

    if not 0 <= args.min_confidence <= 1:
        print("error: min-confidence must be in [0, 1]", file=sys.stderr)
        return 2
    try:
        with args.detections.open(newline="", encoding="utf-8-sig") as handle:
            detections = list(csv.DictReader(handle))
        with args.gps.open(newline="", encoding="utf-8-sig") as handle:
            gps_rows = list(csv.DictReader(handle))
        features, skipped = build_features(detections, gps_rows, args.min_confidence)
        collection = {"type": "FeatureCollection", "features": features}
        args.output.write_text(json.dumps(collection, indent=2), encoding="utf-8")
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(f"GeoJSON features written: {len(features)}")
    print(f"Detections skipped due to missing/invalid GPS or malformed fields: {skipped}")
    print(f"Output: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
