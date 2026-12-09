import tempfile
import unittest
from pathlib import Path

from pothole_pipeline.dataset import validate_dataset


class DatasetValidationTests(unittest.TestCase):
    def test_valid_yolo_dataset(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "images/train").mkdir(parents=True)
            (root / "images/val").mkdir(parents=True)
            (root / "labels/train").mkdir(parents=True)
            (root / "labels/val").mkdir(parents=True)
            (root / "images/train/a.jpg").write_bytes(b"test")
            (root / "images/val/b.jpg").write_bytes(b"test")
            (root / "labels/train/a.txt").write_text("0 0.5 0.5 0.2 0.2\n")
            yaml_file = root / "data.yaml"
            yaml_file.write_text(
                "path: .\ntrain: images/train\nval: images/val\nnames: [pothole]\n"
            )
            issues, stats = validate_dataset(yaml_file)
            self.assertEqual(issues, [])
            self.assertEqual(stats["images"], 2)
            self.assertEqual(stats["objects"], 1)

    def test_invalid_normalized_box_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "images/train").mkdir(parents=True)
            (root / "images/val").mkdir(parents=True)
            (root / "labels/train").mkdir(parents=True)
            (root / "images/train/a.jpg").write_bytes(b"test")
            (root / "images/val/b.jpg").write_bytes(b"test")
            (root / "labels/train/a.txt").write_text("0 1.5 0.5 0.2 0.2\n")
            yaml_file = root / "data.yaml"
            yaml_file.write_text(
                "path: .\ntrain: images/train\nval: images/val\nnames: [pothole]\n"
            )
            issues, _ = validate_dataset(yaml_file)
            self.assertTrue(any("normalized values" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
