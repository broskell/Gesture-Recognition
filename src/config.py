"""Configuration management module for HandGesture Studio.

Contains AppConfig for storing runtime settings, camera settings, and directory paths.
"""

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Tuple


@dataclass
class CameraConfig:
    """Settings for OpenCV webcam capture."""
    device_index: int = 0
    target_width: int = 640
    target_height: int = 480
    target_fps: int = 30


@dataclass
class DetectorConfig:
    """Parameters for MediaPipe Hands model."""
    static_image_mode: bool = False
    max_num_hands: int = 2
    model_complexity: int = 1
    min_detection_confidence: float = 0.5
    min_tracking_confidence: float = 0.5


@dataclass
class UIConfig:
    """Window size and drawing colors."""
    window_title: str = "HandGesture Studio"
    window_size: Tuple[int, int] = (1280, 720)
    camera_panel_size: Tuple[int, int] = (640, 480)
    enable_dark_mode: bool = True


@dataclass
class PathConfig:
    """Paths to resources, datasets, and configurations."""
    root_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent)
    model_config: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "models" / "gestures.yaml")
    dataset_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "datasets")
    log_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "logs")


@dataclass
class AppConfig:
    """Global configuration wrapper for HandGesture Studio."""
    camera: CameraConfig = field(default_factory=CameraConfig)
    detector: DetectorConfig = field(default_factory=DetectorConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    paths: PathConfig = field(default_factory=PathConfig)
    
    # Modes
    explain_mode: bool = False
    debug_mode: bool = False
    
    # Dataset recording status
    record_dataset: bool = False
    active_dataset_label: str = "default"

    def __post_init__(self) -> None:
        """Create necessary directories after initialization."""
        self.paths.dataset_dir.mkdir(exist_ok=True)
        self.paths.log_dir.mkdir(exist_ok=True)


# Default global configurations
app_config = AppConfig()
