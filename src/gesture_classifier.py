"""Gesture classification module for HandGesture Studio.

Implements the RuleBasedGestureClassifier which matches HandFeatures against
GestureDefinitions and returns a detailed ClassificationResult.
"""

from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from src.logger import logger
from src.gesture_loader import GestureDefinition, DistanceConstraint, OrientationConstraint
from src.feature_extractor import HandFeatures
from src.utils import calculate_distance


@dataclass
class ClassificationResult:
    """Detailed result of the classification process for a single hand gesture."""
    name: str                       # Gesture name (e.g., "Peace", or "Unknown")
    confidence: float               # Confidence percentage [0.0 - 100.0]
    matched_rules: List[str]        # List of descriptions of passed rules
    failed_rules: List[str]         # List of descriptions of failed rules
    total_rules: int                # Count of total checked rules


class RuleBasedGestureClassifier:
    """Classifies hand gestures based on declarative configuration rules."""

    def __init__(self, gestures: List[GestureDefinition]) -> None:
        """Initializes the classifier with a database of gesture rules.

        Args:
            gestures: List of GestureDefinition objects loaded from YAML.
        """
        self.gestures = gestures
        logger.info(f"Classifier loaded with {len(self.gestures)} gesture rules.")

    def classify(self, features: HandFeatures) -> ClassificationResult:
        """Evaluates hand features against all defined gestures to find the best match.

        Args:
            features: Calculated HandFeatures for the hand.

        Returns:
            ClassificationResult: The match details for the best fitting gesture.
        """
        candidates: List[Tuple[GestureDefinition, ClassificationResult]] = []

        for gesture in self.gestures:
            matched_rules: List[str] = []
            failed_rules: List[str] = []
            
            # 1. Evaluate Finger States (5 rules)
            for finger in ["thumb", "index", "middle", "ring", "pinky"]:
                expected = gesture.finger_states[finger]
                actual = features.finger_states[finger]
                
                if expected == "ANY":
                    matched_rules.append(f"Finger state: {finger} is ANY (Actual: {actual})")
                elif expected == actual:
                    matched_rules.append(f"Finger state: {finger} is {expected} (Actual: {actual})")
                else:
                    failed_rules.append(f"Finger state: {finger} expected {expected} but actual is {actual}")

            # 2. Evaluate Distance Constraints
            for idx, dc in enumerate(gesture.distance_constraints):
                # Calculate current normalized distance
                dist = calculate_distance(
                    features.raw_landmarks[dc.joint_a],
                    features.raw_landmarks[dc.joint_b]
                ) / features.palm_size
                
                # Check operator
                if dc.operator == "less_than":
                    passed = dist < dc.threshold
                    op_str = "<"
                else:
                    passed = dist > dc.threshold
                    op_str = ">"
                
                rule_desc = f"Distance between joint {dc.joint_a} and {dc.joint_b} is {dist:.2f} (Rule: {op_str} {dc.threshold:.2f})"
                if passed:
                    matched_rules.append(rule_desc)
                else:
                    failed_rules.append(rule_desc)

            # 3. Evaluate Orientation Constraints
            for idx, oc in enumerate(gesture.orientation_constraints):
                # Get coordinates
                axis_idx = 0 if oc.axis == "x" else 1
                coord_a = features.raw_landmarks[oc.joint_a][axis_idx]
                coord_b = features.raw_landmarks[oc.joint_b][axis_idx]
                
                if oc.operator == "less_than":
                    passed = coord_a < coord_b
                    op_str = "<"
                else:
                    passed = coord_a > coord_b
                    op_str = ">"
                    
                rule_desc = f"Joint {oc.joint_a} coord {coord_a:.2f} {op_str} Joint {oc.joint_b} coord {coord_b:.2f} on {oc.axis.upper()}-axis"
                if passed:
                    matched_rules.append(rule_desc)
                else:
                    failed_rules.append(rule_desc)

            # Calculate confidence match ratio
            total_rules = len(matched_rules) + len(failed_rules)
            confidence = (len(matched_rules) / total_rules) * 100.0 if total_rules > 0 else 0.0

            result = ClassificationResult(
                name=gesture.name,
                confidence=confidence,
                matched_rules=matched_rules,
                failed_rules=failed_rules,
                total_rules=total_rules
            )
            
            # A gesture is a candidate if it matches all of its rules (100% confidence)
            # Or if it has high confidence (e.g., > 90%)
            # We enforce 100% match to ensure strict reliability, but allow it to rank
            if confidence >= 100.0:
                candidates.append((gesture, result))

        # Select the best match
        if not candidates:
            return ClassificationResult(
                name="Unknown",
                confidence=0.0,
                matched_rules=[],
                failed_rules=["No gesture definition matched all rules."],
                total_rules=0
            )

        # Sort candidates:
        # We prefer gestures with MORE constraints first (more specific gestures take priority over generic ones)
        # For example, "Victory" has a distance constraint, whereas "Peace" has none.
        # If both match (100%), Victory is more specific, so it should rank higher.
        candidates.sort(key=lambda item: (len(item[0].distance_constraints) + len(item[0].orientation_constraints)), reverse=True)
        
        return candidates[0][1]
