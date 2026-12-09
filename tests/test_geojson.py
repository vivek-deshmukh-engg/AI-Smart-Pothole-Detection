import unittest

from pothole_pipeline.geojson import build_features


class GeoJsonTests(unittest.TestCase):
    def test_valid_gps_detection_becomes_feature(self):
        detections = [{
            "image_name": "frame001.jpg",
            "class_id": "0",
            "class_name": "pothole",
            "confidence": "0.91",
            "x1": "10",
            "y1": "20",
            "x2": "50",
            "y2": "80",
        }]
        gps = [{
            "image_name": "frame001.jpg",
            "timestamp": "2026-01-01T10:00:00Z",
            "latitude": "18.5204",
            "longitude": "73.8567",
            "gps_valid": "true",
        }]
        features, skipped = build_features(detections, gps)
        self.assertEqual(skipped, 0)
        self.assertEqual(len(features), 1)
        self.assertEqual(features[0]["geometry"]["coordinates"], [73.8567, 18.5204])
        self.assertEqual(features[0]["properties"]["review_status"], "pending")

    def test_invalid_gps_is_not_exported(self):
        detections = [{"image_name": "frame002.jpg", "confidence": "0.9"}]
        gps = [{
            "image_name": "frame002.jpg",
            "timestamp": "",
            "latitude": "0",
            "longitude": "0",
            "gps_valid": "false",
        }]
        features, skipped = build_features(detections, gps)
        self.assertEqual(features, [])
        self.assertEqual(skipped, 1)

    def test_low_confidence_is_filtered(self):
        detections = [{"image_name": "frame003.jpg", "confidence": "0.1"}]
        gps = []
        features, skipped = build_features(detections, gps, 0.25)
        self.assertEqual(features, [])
        self.assertEqual(skipped, 0)


if __name__ == "__main__":
    unittest.main()
