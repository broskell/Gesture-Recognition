"""Gesture loader module for HandGesture Studio.

Parses and validates gesture configurations from `models/gestures.yaml`
and translates them into programmatic GestureDefinition objects.
"""

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
import yaml
from src.logger import logger
from src.exceptions import YAMLParseException


@dataclass
class DistanceConstraint:
    """Represents a rule comparing normalized distance between two joints."""
    joint_a: int
    joint_b: int
    operator: str      # "less_than" or "greater_than"
    threshold: float   # Distance value normalized by palm size

    def validate(self) -> None:
        """Validates constraint parameters.

        Raises:
            YAMLParseException: If parameters are invalid.
        """
        if not (0 <= self.joint_a <= 20) or not (0 <= self.joint_b <= 20):
            raise YAMLParseException(f"Invalid joint index: {self.joint_a} or {self.joint_b}. Must be 0-20.")
        if self.operator not in ["less_than", "greater_than"]:
            raise YAMLParseException(f"Invalid operator: {self.operator}. Must be less_than or greater_than.")
        if self.threshold < 0:
            raise YAMLParseException(f"Threshold cannot be negative: {self.threshold}.")


@dataclass
class OrientationConstraint:
    """Represents a rule comparing joint coordinate alignments along X or Y axis."""
    joint_a: int
    joint_b: int
    axis: str          # "x" or "y"
    operator: str      # "less_than" or "greater_than"

    def validate(self) -> None:
        """Validates constraint parameters.

        Raises:
            YAMLParseException: If parameters are invalid.
        """
        if not (0 <= self.joint_a <= 20) or not (0 <= self.joint_b <= 20):
            raise YAMLParseException(f"Invalid joint index: {self.joint_a} or {self.joint_b}. Must be 0-20.")
        if self.axis not in ["x", "y"]:
            raise YAMLParseException(f"Invalid axis: {self.axis}. Must be x or y.")
        if self.operator not in ["less_than", "greater_than"]:
            raise YAMLParseException(f"Invalid operator: {self.operator}. Must be less_than or greater_than.")


@dataclass
class GestureDefinition:
    """Container for a gesture definition parsed from configurations."""
    name: str
    finger_states: Dict[str, str]  # "thumb", "index", etc. -> "OPEN", "CLOSED", or "ANY"
    distance_constraints: List[DistanceConstraint] = field(default_factory=list)
    orientation_constraints: List[OrientationConstraint] = field(default_factory=list)

    def validate(self) -> None:
        """Ensures the configuration structure is sound.

        Raises:
            YAMLParseException: If structure is invalid.
        """
        if not self.name:
            raise YAMLParseException("Gesture name cannot be empty.")
        
        valid_states = {"OPEN", "CLOSED", "ANY"}
        required_fingers = {"thumb", "index", "middle", "ring", "pinky"}
        
        missing_fingers = required_fingers - set(self.finger_states.keys())
        if missing_fingers:
            raise YAMLParseException(f"Gesture '{self.name}' is missing finger definitions: {missing_fingers}")

        for finger, state in self.finger_states.items():
            if state.upper() not in valid_states:
                raise YAMLParseException(
                    f"Gesture '{self.name}' has invalid state for '{finger}': {state}. "
                    f"Must be one of {valid_states}"
                )
            self.finger_states[finger] = state.upper()

        for dist_c in self.distance_constraints:
            dist_c.validate()

        for orient_c in self.orientation_constraints:
            orient_c.validate()


class GestureLoader:
    """Handles parsing and extraction of gesture database files."""

    @staticmethod
    def load_from_yaml(file_path: Path) -> List[GestureDefinition]:
        """Loads and parses gesture definitions from a YAML file.

        Args:
            file_path: Absolute path to the gestures.yaml file.

        Returns:
            List[GestureDefinition]: List of loaded gesture rules.

        Raises:
            YAMLParseException: If loading or parsing fails.
        """
        logger.info(f"Loading gesture definitions from {file_path}...")
        
        if not file_path.exists():
            logger.warning(f"Configuration file not found at {file_path}. Loading built-in default gestures.")
            return GestureLoader.get_default_gestures()

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except Exception as error:
            logger.error(f"Failed to read/parse YAML: {error}")
            raise YAMLParseException(f"YAML parsing error: {error}")

        if not isinstance(data, list):
            logger.error("Gestures YAML must be formatted as a list.")
            raise YAMLParseException("Invalid YAML root: expected list of gestures.")

        gestures: List[GestureDefinition] = []
        for index, item in enumerate(data):
            try:
                name = item.get("name")
                finger_states = item.get("finger_states")
                
                if not name or not finger_states:
                    raise YAMLParseException("Each gesture entry must specify 'name' and 'finger_states'.")

                # Parse distance constraints
                dist_constraints: List[DistanceConstraint] = []
                for dc in item.get("distance_constraints", []):
                    dist_constraints.append(DistanceConstraint(
                        joint_a=int(dc["joint_a"]),
                        joint_b=int(dc["joint_b"]),
                        operator=str(dc["operator"]),
                        threshold=float(dc["threshold"])
                    ))

                # Parse orientation constraints
                orient_constraints: List[OrientationConstraint] = []
                for oc in item.get("orientation_constraints", []):
                    orient_constraints.append(OrientationConstraint(
                        joint_a=int(oc["joint_a"]),
                        joint_b=int(oc["joint_b"]),
                        axis=str(oc["axis"]),
                        operator=str(oc["operator"])
                    ))

                definition = GestureDefinition(
                    name=name,
                    finger_states=finger_states,
                    distance_constraints=dist_constraints,
                    orientation_constraints=orient_constraints
                )
                definition.validate()
                gestures.append(definition)
                
            except Exception as error:
                logger.error(f"Error parsing gesture entry index {index}: {error}")
                raise YAMLParseException(f"Entry {index} invalid: {error}")

        logger.info(f"Successfully loaded {len(gestures)} gesture definitions.")
        return gestures

    @staticmethod
    def get_default_gestures() -> List[GestureDefinition]:
        """Provides default fallback definitions for common gestures.

        Returns:
            List[GestureDefinition]: Default rule list.
        """
        # We model Thumbs Up, Fist, and Open Palm as hardcoded defaults if YAML is missing
        return [
            GestureDefinition(
                name="Open Palm",
                finger_states={"thumb": "OPEN", "index": "OPEN", "middle": "OPEN", "ring": "OPEN", "pinky": "OPEN"}
            ),
            GestureDefinition(
                name="Five Fingers",
                finger_states={"thumb": "OPEN", "index": "OPEN", "middle": "OPEN", "ring": "OPEN", "pinky": "OPEN"}
            ),
            GestureDefinition(
                name="Closed Fist",
                finger_states={"thumb": "CLOSED", "index": "CLOSED", "middle": "CLOSED", "ring": "CLOSED", "pinky": "CLOSED"}
            ),
            GestureDefinition(
                name="Thumbs Up",
                finger_states={"thumb": "OPEN", "index": "CLOSED", "middle": "CLOSED", "ring": "CLOSED", "pinky": "CLOSED"},
                orientation_constraints=[OrientationConstraint(joint_a=4, joint_b=2, axis="y", operator="less_than")]
            ),
            GestureDefinition(
                name="Peace",
                finger_states={"thumb": "CLOSED", "index": "OPEN", "middle": "OPEN", "ring": "CLOSED", "pinky": "CLOSED"}
            )
        ]
