# Dataset directory

No pothole image dataset or trained weights are included in this repository.

For training, prepare a YOLO object-detection dataset with this structure:

```text
your-pothole-dataset/
├── images/
│   ├── train/
│   └── val/
└── labels/
    ├── train/
    └── val/
```

Each image's label file uses one row per bounding box:

```text
class_id x_center y_center width height
```

Coordinates and dimensions must be normalized to the range [0, 1]. Class IDs must match the `names` mapping in your dataset YAML. Negative images may have no label file.

Use [configs/pothole_dataset.yaml](../configs/pothole_dataset.yaml) as a template. Record the dataset source, license, collection conditions, annotation rules, split method and class distribution before training. Split by recording session or location where possible to reduce near-duplicate leakage.

Do not publish faces, vehicle registration plates or other personal information without appropriate permission and privacy review.
