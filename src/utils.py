"""Utility functions module for HandGesture Studio.

Contains mathematical helper functions for distance, angles, and system metrics.
"""

import json
import math
import time
from pathlib import Path
from typing import Dict, Tuple, List, Union


def calculate_distance(
    point_a: Tuple[float, float, float], 
    point_b: Tuple[float, float, float], 
    use_3d: bool = True
) -> float:
    """Calculates the Euclidean distance between two points in 2D or 3D space.

    Args:
        point_a: Coordinate tuple (x, y, z).
        point_b: Coordinate tuple (x, y, z).
        use_3d: If True, includes the z-axis (depth) in calculations.

    Returns:
        float: The Euclidean distance.
    """
    dx = point_a[0] - point_b[0]
    dy = point_a[1] - point_b[1]
    dz = point_a[2] - point_b[2] if use_3d and len(point_a) > 2 and len(point_b) > 2 else 0.0
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def calculate_angle(
    point_a: Tuple[float, float, float],
    point_b: Tuple[float, float, float],
    point_c: Tuple[float, float, float]
) -> float:
    """Calculates the angle (in degrees) at joint B formed by vectors BA and BC.

    Args:
        point_a: Tip point of vector BA.
        point_b: Vertex point (joint B).
        point_c: Base point of vector BC.

    Returns:
        float: Angle in degrees between 0.0 and 180.0. Returns 0.0 on zero magnitude.
    """
    # Vectors BA and BC
    vector_ba = (point_a[0] - point_b[0], point_a[1] - point_b[1], point_a[2] - point_b[2] if len(point_a) > 2 else 0.0)
    vector_bc = (point_c[0] - point_b[0], point_c[1] - point_b[1], point_c[2] - point_b[2] if len(point_c) > 2 else 0.0)

    # Dot product
    dot_product = vector_ba[0] * vector_bc[0] + vector_ba[1] * vector_bc[1] + vector_ba[2] * vector_bc[2]

    # Magnitudes
    magnitude_ba = math.sqrt(vector_ba[0]**2 + vector_ba[1]**2 + vector_ba[2]**2)
    magnitude_bc = math.sqrt(vector_bc[0]**2 + vector_bc[1]**2 + vector_bc[2]**2)

    if magnitude_ba == 0 or magnitude_bc == 0:
        return 0.0

    # Cosine of angle
    cosine_value = dot_product / (magnitude_ba * magnitude_bc)
    # Clamp cosine_value to [-1.0, 1.0] to avoid float precision errors
    cosine_value = max(-1.0, min(1.0, cosine_value))

    # Angle in degrees
    angle_radians = math.acos(cosine_value)
    return math.degrees(angle_radians)


def get_system_metrics() -> Tuple[float, float]:
    """Retrieves current CPU and RAM usage percentages.

    Uses psutil if available, otherwise returns fallback dummy metrics of 0.0.

    Returns:
        Tuple[float, float]: (CPU Usage %, RAM Usage %)
    """
    try:
        import psutil
        cpu_percent = psutil.cpu_percent()
        ram_percent = psutil.virtual_memory().percent
        return cpu_percent, ram_percent
    except ImportError:
        # Fallback if psutil is not installed
        return 0.0, 0.0


def save_dataset_sample(
    label: str,
    raw_landmarks: List[Tuple[float, float, float]],
    finger_states: Dict[str, str],
    confidence: float,
    handedness: str,
    resolution: Tuple[int, int],
    dataset_dir: Path
) -> Path:
    """Saves a single gesture landmark data sample to disk as JSON.

    Saves files structured like: dataset_dir/<label>/<timestamp>.json.

    Args:
        label: The category/gesture name.
        raw_landmarks: Raw normalized landmarks list.
        finger_states: Dictionary of OPEN/CLOSED finger states.
        confidence: Prediction classification confidence.
        handedness: "Left" or "Right" handedness.
        resolution: Camera image width and height.
        dataset_dir: Path to the root datasets directory.

    Returns:
        Path: The file path of the saved JSON sample.
    """
    category_dir = dataset_dir / label.lower().replace(" ", "_")
    category_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp_ms = int(time.time() * 1000)
    file_path = category_dir / f"{timestamp_ms}.json"
    
    sample_data = {
        "label": label,
        "timestamp": timestamp_ms,
        "handedness": handedness,
        "confidence": confidence,
        "camera_resolution": {
            "width": resolution[0],
            "height": resolution[1]
        },
        "finger_states": finger_states,
        "landmarks": [
            {"index": idx, "x": pt[0], "y": pt[1], "z": pt[2]}
            for idx, pt in enumerate(raw_landmarks)
        ]
    }
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(sample_data, f, indent=4)
        
    return file_path
