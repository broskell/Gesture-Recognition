"""Unit tests for configuration loaders and YAML parsers in HandGesture Studio."""

import unittest
from pathlib import Path
from src.gesture_loader import GestureLoader, GestureDefinition, DistanceConstraint, OrientationConstraint
from src.exceptions import YAMLParseException


class TestGestureLoader(unittest.TestCase):
    """Test suite targeting YAML validator and loading mechanics."""

    def test_default_gestures_validity(self) -> None:
        """Verifies that hardcoded default gestures conform to validation criteria."""
        defaults = GestureLoader.get_default_gestures()
        self.assertGreater(len(defaults), 0)
        for gesture in defaults:
            try:
                gesture.validate()
            except YAMLParseException as error:
                self.fail(f"Default gesture '{gesture.name}' failed validation check: {error}")

    def test_invalid_finger_state_fails(self) -> None:
        """Ensures that incorrect finger states trigger validation errors."""
        invalid_gesture = GestureDefinition(
            name="Broken Hand",
            finger_states={"thumb": "FLAPPED", "index": "OPEN", "middle": "OPEN", "ring": "OPEN", "pinky": "OPEN"}
        )
        with self.assertRaises(YAMLParseException):
            invalid_gesture.validate()

    def test_missing_finger_definition_fails(self) -> None:
        """Ensures that missing finger names in definitions trigger validation errors."""
        invalid_gesture = GestureDefinition(
            name="Missing Finger",
            finger_states={"index": "OPEN", "middle": "OPEN", "ring": "OPEN", "pinky": "OPEN"}
        )
        with self.assertRaises(YAMLParseException):
            invalid_gesture.validate()

    def test_invalid_joint_index_fails(self) -> None:
        """Ensures joint index boundaries are strictly checked (0-20)."""
        dc = DistanceConstraint(joint_a=25, joint_b=8, operator="less_than", threshold=0.5)
        with self.assertRaises(YAMLParseException):
            dc.validate()


if __name__ == "__main__":
    unittest.main()
