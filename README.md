# AI-Based Smart Pothole Detection and Geo-Tagged Reporting

A Python reference pipeline for validating a YOLO object-detection dataset, training/inferencing a user-supplied pothole detector, and associating detections with GPS records to create GeoJSON reports. The proposed toll/reward feature is not implemented in this repository.

> **Honest implementation status:** The repository contains dataset validation, configurable YOLO training and inference entry points, CSV export of detected boxes, GPS-validity-aware GeoJSON generation, unit tests and a CI workflow. No pothole dataset, trained weights, measured accuracy, camera/GPS hardware integration or road test results are included. The model must be trained using a real, permission-cleared dataset before inference can be performed.

## 1. Implemented pipeline

```text
Labelled road images
        |
        v
YOLO dataset validator
        |
        v
YOLO training script (user dataset + model)
        |
        v
Trained weights (best.pt)
        |
        v
Image / video inference
        |
        +--> annotated output
        +--> detections.csv
                    |
GPS capture log ----+
                    |
                    v
       Image-name matching + GPS validity check
                    |
                    v
             GeoJSON reports
```

The pipeline is modular. It does not claim that every stage has been run on a real dataset or device.

## 2. Repository structure

```text
AI-Smart-Pothole-Detection/
├── configs/
│   └── pothole_dataset.yaml
├── data/
│   └── README.md
├── src/pothole_pipeline/
│   ├── __init__.py
│   ├── dataset.py
│   ├── train.py
│   ├── infer.py
│   └── geojson.py
├── tests/
│   ├── test_dataset.py
│   └── test_geojson.py
├── pyproject.toml
└── README.md
```

## 3. Setup

Requires Python 3.10 or later.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS / Linux:
source .venv/bin/activate

python -m pip install -e .
```

Install optional AI dependencies for YOLO training and inference:

```bash
python -m pip install -e ".[ai]"
```

The core dataset and GeoJSON utilities use PyYAML and the Python standard library. The optional AI extra installs Ultralytics and OpenCV.

## 4. Prepare and validate a dataset

Use YOLO object-detection format:

```text
dataset/
├── images/
│   ├── train/
│   └── val/
└── labels/
    ├── train/
    └── val/
```

Each annotation row is:

```text
class_id x_center y_center width height
```

The four box values must be normalized to [0, 1]. Class IDs must match the dataset YAML names. See [data/README.md](data/README.md) and [configs/pothole_dataset.yaml](configs/pothole_dataset.yaml).

Update the YAML paths for your actual dataset, then run:

```bash
pothole-check-dataset configs/pothole_dataset.yaml
```

The validator checks required train/validation paths, image availability, label syntax, class IDs and normalized bounding-box values. Missing label files are permitted for negative images.

## 5. Train a model

After dataset validation:

```bash
pothole-train --data configs/pothole_dataset.yaml --model yolo11n.pt --epochs 100 --imgsz 640 --batch 16 --name pothole-baseline
```

This uses the Ultralytics YOLO API and downloads/loads the selected starting model as required by the installed package. Choose a model and training configuration based on available hardware. Record the exact dataset version, split, model checkpoint, package versions and experiment settings when reporting results.

## 6. Run inference

Use the trained checkpoint produced by your training run:

```bash
pothole-infer --weights runs/pothole/pothole-baseline/weights/best.pt --source path/to/test-images --conf 0.25 --detections-csv detections.csv
```

The script saves annotated predictions and writes a CSV containing image name, class, confidence and bounding-box coordinates.

## 7. Associate detections with GPS and export GeoJSON

Create a GPS CSV with these fields:

```csv
image_name,timestamp,latitude,longitude,gps_valid
frame001.jpg,2026-01-01T10:00:00Z,18.5204,73.8567,true
```

The image name is the join key. Only records with a valid GPS flag (true, 1 or yes) and valid latitude/longitude ranges are exported.

```bash
pothole-export-geojson --detections detections.csv --gps gps_log.csv --min-confidence 0.25 --output pothole_reports.geojson
```

The GeoJSON output uses [longitude, latitude] coordinate order and marks each report as pending for human review. Invalid or missing GPS matches are skipped rather than assigned fabricated coordinates.

## 8. Run tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the unit tests on pushes and pull requests. Check the Actions tab for the latest result.

## 9. Evaluation requirements

For a meaningful model report, measure:
- Precision, recall, F1-score and mAP at a stated IoU threshold.
- Per-condition performance (day/night, shadows, rain, wet roads, road repairs).
- False detections per kilometre or recording hour.
- Inference latency and frame rate on the target device.
- GPS fix availability and location error.
- Duplicate reports and human verification rate.

Split data by location or recording session where possible to reduce near-duplicate leakage. Do not report training accuracy as test performance.

## 10. Toll/reward concept — not implemented

The project title mentions a geo-tagged toll/reward system, but the current code stops at generating candidate GeoJSON reports for human review. It does not identify road ownership, verify that a pothole is actionable, assign a reward, collect a toll, process a payment, maintain a user wallet or prevent duplicate/fraudulent reports. Those features require an approved authority workflow, identity and privacy design, secure payment infrastructure, auditability and dispute handling. Do not present them as completed features.

## 11. Limitations and safety

- No dataset or trained weights are bundled.
- GPS capture hardware and camera acquisition are not implemented in this repository; the GPS CSV is an integration contract.
- A visual detection is a candidate pothole report, not an official road-condition assessment.
- Shadows, water, manholes, patches, speed breakers and road texture can cause false detections.
- Capture only from a safely mounted device. Do not handle a phone or camera while driving.
- Avoid publishing faces, number plates or other personal data without appropriate permission.
- Reports should be reviewed before submission to a road authority.

## Author

**Vivek Deshmukh** · Electronics and Telecommunication Engineering
