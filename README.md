# AI-Based Smart Pothole Detection

A proposed road-condition monitoring project to investigate pothole identification using image-based or sensor-based observations, with location tagging and a map-oriented reporting workflow.

> **Project status: Concept / documentation stage.** No source code, trained model, labelled pothole dataset, deployed device, GPS integration, measured accuracy or field-test result has been added to this repository yet. The design below is a proposal for implementation.

## 1. Problem statement

Potholes can affect road safety, ride comfort and vehicle condition. Manual reporting depends on people noticing and submitting a defect. A detection and reporting workflow could help identify candidate pothole locations and organize them for inspection.

An automated system must distinguish potholes from shadows, road patches, manholes, water, speed breakers and surface texture changes. Detection output should be treated as a candidate report requiring verification, not as an official road-condition assessment.

## 2. Proposed objectives

- Detect pothole candidates from road-facing camera images or video.
- Associate detections with GPS coordinates when a valid fix is available.
- Record timestamp, confidence and image evidence.
- Reduce duplicate reports for the same road segment.
- Display verified and unverified reports on a map/dashboard.
- Evaluate model performance under different lighting, weather and road conditions.

## 3. Proposed architecture

```text
Road-facing camera
        |
        v
Frame capture and quality checks
        |
        v
Pothole detector (candidate ML model)
        |
        +------> Confidence / bounding box
        |
        v
GPS + timestamp association
        |
        v
Duplicate filtering and event storage
        |
        v
Map / dashboard / inspection queue
```

A smartphone, embedded Linux device or microcontroller-plus-camera architecture may be considered. The final platform depends on model size, frame rate, power budget and connectivity requirements.

## 4. Candidate implementation options

| Option | Strength | Trade-off |
|---|---|---|
| Camera + object detection | Visual evidence and location-specific detection | Requires labelled images and sufficient compute |
| Smartphone-based inference | Faster prototype development and integrated GPS | Device variability, battery and mounting constraints |
| Embedded edge inference | Potentially standalone operation | Model optimization and hardware integration effort |
| Vibration-based detection | Can capture vehicle response to road irregularities | Hard to distinguish potholes from speed breakers, braking and vehicle-specific effects |

The first prototype should choose one primary sensing path rather than combining every option at once.

## 5. Proposed AI workflow

1. Collect images/video from permitted, safe road observations.
2. Annotate potholes with a consistent bounding-box or segmentation format.
3. Split data by recording session or location to reduce leakage.
4. Train a suitable detector and keep a fixed test set.
5. Evaluate precision, recall, F1-score and mAP at a stated IoU threshold.
6. Test on unseen roads, lighting conditions and weather.
7. Optimize for the target device only after establishing the software baseline.

Do not claim a model's accuracy from training metrics alone. Location and time should be associated with the frame that produced the detection, and invalid GPS fixes must be flagged.

## 6. Proposed event data fields

| Field | Description |
|---|---|
| event_id | Unique event identifier |
| timestamp | Capture time with timezone |
| latitude / longitude | GPS location, nullable when no valid fix exists |
| confidence | Model confidence score |
| bounding_box | Detected image region, if object detection is used |
| image_reference | Local or remote evidence reference |
| review_status | Pending, verified, rejected or duplicate |
| device_id | Non-sensitive identifier for the reporting device |

Avoid publishing faces, vehicle registration plates or other personal data in public datasets without an appropriate legal basis and privacy review.

## 7. Evaluation plan

- Precision and recall on a held-out test set.
- mAP for object detection or IoU/Dice for segmentation.
- False detections per kilometre or per recording hour.
- GPS location error under documented conditions.
- Inference latency and frame rate on the target device.
- Performance under shadows, rain, low light and different road surfaces.

No numerical results are claimed until testing is completed.

## 8. Proposed repository structure

```text
AI-Smart-Pothole-Detection/
├── README.md
├── docs/
│   ├── requirements.md
│   ├── dataset-and-annotation.md
│   ├── model-selection.md
│   └── testing-protocol.md
├── data/
│   └── README.md
├── notebooks/
├── src/
│   ├── capture/
│   ├── detection/
│   ├── geotagging/
│   └── reporting/
├── models/
│   └── README.md
├── dashboard/
└── results/
    └── README.md
```

## 9. Safety and deployment

Capture data only from a safely mounted device and do not operate a phone or camera manually while driving. Do not obstruct the driver's view or vehicle controls. Reports should be reviewed before being sent to a road authority. A prototype is not a substitute for road inspection or emergency reporting procedures.

## 10. Immediate next steps

- Decide camera-based or vibration-based first prototype.
- Select a dataset and document its license.
- Define target device and inference constraints.
- Create a reproducible baseline and evaluation split.
- Add GPS association and event de-duplication.
- Publish real test videos/images only when privacy and permissions allow.

## Author

**Vivek Deshmukh** · Electronics and Telecommunication Engineering
