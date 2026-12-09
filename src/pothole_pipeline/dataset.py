"""Validate a YOLO-format object-detection dataset before training."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Any

import yaml

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def _as_paths(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return value
    raise ValueError("dataset split must be a path string or list of path strings")


def validate_dataset(data_yaml: Path) -> tuple[list[str], dict[str, int]]:
    config = yaml.safe_load(data_yaml.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("dataset YAML must contain a mapping")

    names = config.get("names")
    if isinstance(names, list):
        class_count = len(names)
    elif isinstance(names, dict):
        class_count = len(names)
    else:
        raise ValueError("dataset YAML must define names as a list or mapping")
    if class_count < 1:
        raise ValueError("dataset must define at least one class")

    root_value = config.get("path", ".")
    root = Path(root_value)
    if not root.is_absolute():
        root = (data_yaml.parent / root).resolve()

    issues: list[str] = []
    stats = {"classes": class_count, "images": 0, "label_files": 0, "objects": 0}

    for split in ("train", "val"):
        if split not in config:
            issues.append(f"missing required split: {split}")
            continue
        for relative in _as_paths(config[split]):
            image_dir = Path(relative)
            if not image_dir.is_absolute():
                image_dir = root / image_dir
            if not image_dir.exists():
                issues.append(f"{split} image path does not exist: {image_dir}")
                continue
            if not image_dir.is_dir():
                issues.append(f"{split} path is not a directory: {image_dir}")
                continue

            images = sorted(p for p in image_dir.rglob("*") if p.suffix.lower() in IMAGE_SUFFIXES)
            if not images:
                issues.append(f"no supported images found in: {image_dir}")
                continue
            stats["images"] += len(images)

            # Standard Ultralytics layout: .../images/... -> .../labels/...
            label_dir = Path(str(image_dir).replace("/images/", "/labels/"))
            if label_dir == image_dir:
                label_dir = image_dir.parent / "labels" / image_dir.name
            for image_path in images:
                relative_image = image_path.relative_to(image_dir)
                label_path = label_dir / relative_image.with_suffix(".txt")
                if not label_path.exists():
                    # YOLO permits images with no objects; report rather than reject.
                    continue
                stats["label_files"] += 1
                for line_number, line in enumerate(label_path.read_text(encoding="utf-8").splitlines(), 1):
                    if not line.strip():
                        continue
                    parts = line.split()
                    if len(parts) != 5:
                        issues.append(f"{label_path}:{line_number}: expected 5 YOLO fields")
                        continue
                    try:
                        class_id = int(parts[0])
                        x_center, y_center, width, height = map(float, parts[1:])
                    except ValueError:
                        issues.append(f"{label_path}:{line_number}: fields must be numeric")
                        continue
                    if not 0 <= class_id < class_count:
                        issues.append(f"{label_path}:{line_number}: class id outside 0..{class_count - 1}")
                        continue
                    if not all(0.0 <= v <= 1.0 for v in (x_center, y_center, width, height)):
                        issues.append(f"{label_path}:{line_number}: normalized values must be in [0, 1]")
                        continue
                    if width == 0 or height == 0:
                        issues.append(f"{label_path}:{line_number}: box width and height must be positive")
                        continue
                    stats["objects"] += 1

    return issues, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a YOLO object-detection dataset YAML.")
    parser.add_argument("data_yaml", type=Path)
    args = parser.parse_args()
    try:
        issues, stats = validate_dataset(args.data_yaml)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"Classes: {stats['classes']}")
    print(f"Images: {stats['images']}")
    print(f"Label files found: {stats['label_files']}")
    print(f"Valid object rows: {stats['objects']}")
    if issues:
        print(f"Issues: {len(issues)}")
        for issue in issues:
            print(f"- {issue}")
        return 1
    print("Dataset structure and label rows passed validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
