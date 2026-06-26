"""Unit tests for the rule-based gesture classifier engine in HandGesture Studio."""

import unittest
from src.gesture_loader import GestureDefinition
from src.gesture_classifier import RuleBasedGestureClassifier
from src.feature_extractor import HandFeatures


class TestGestureClassifier(unittest.TestCase):
    """Test suite validating match logic and classification ranking."""

    def setUp(self) -> None:
        """Sets up a mock database of gestures and a baseline hand structure."""
        self.definitions = [
            GestureDefinition(
                name="Fist",
                finger_states={"thumb": "CLOSED", "index": "CLOSED", "middle": "CLOSED", "ring": "CLOSED", "pinky": "CLOSED"}
            ),
            GestureDefinition(
                name="Point",
                finger_states={"thumb": "CLOSED", "index": "OPEN", "middle": "CLOSED", "ring": "CLOSED", "pinky": "CLOSED"}
            )
        ]
        self.classifier = RuleBasedGestureClassifier(self.definitions)

        # Baseline dummy raw landmarks (21 points)
        self.mock_landmarks = [(0.0, 0.0, 0.0) for _ in range(21)]

    def test_classify_matching_fist(self) -> None:
        """Verifies correct classification of Fist when mock states align."""
        mock_features = HandFeatures(
            finger_states={"thumb": "CLOSED", "index": "CLOSED", "middle": "CLOSED", "ring": "CLOSED", "pinky": "CLOSED"},
            finger_angles={name: 45.0 for name in ["thumb", "index", "middle", "ring", "pinky"]},
            normalized_distances={},
            hand_rotation=0.0,
            palm_size=1.0,
            handedness="Right",
            raw_landmarks=self.mock_landmarks
        )

        result = self.classifier.classify(mock_features)
        self.assertEqual(result.name, "Fist")
        self.assertEqual(result.confidence, 100.0)

    def test_classify_matching_point(self) -> None:
        """Verifies correct classification of Point when mock states align."""
        mock_features = HandFeatures(
            finger_states={"thumb": "CLOSED", "index": "OPEN", "middle": "CLOSED", "ring": "CLOSED", "pinky": "CLOSED"},
            finger_angles={name: 45.0 for name in ["thumb", "index", "middle", "ring", "pinky"]},
            normalized_distances={},
            hand_rotation=0.0,
            palm_size=1.0,
            handedness="Right",
            raw_landmarks=self.mock_landmarks
        )

        result = self.classifier.classify(mock_features)
        self.assertEqual(result.name, "Point")
        self.assertEqual(result.confidence, 100.0)

    def test_classify_unknown(self) -> None:
        """Verifies that an unknown finger combination returns 'Unknown' with 0% confidence."""
        mock_features = HandFeatures(
            finger_states={"thumb": "OPEN", "index": "OPEN", "middle": "CLOSED", "ring": "CLOSED", "pinky": "CLOSED"},
            finger_angles={name: 45.0 for name in ["thumb", "index", "middle", "ring", "pinky"]},
            normalized_distances={},
            hand_rotation=0.0,
            palm_size=1.0,
            handedness="Right",
            raw_landmarks=self.mock_landmarks
        )

        result = self.classifier.classify(mock_features)
        self.assertEqual(result.name, "Unknown")
        self.assertEqual(result.confidence, 0.0)


if __name__ == "__main__":
    unittest.main()
