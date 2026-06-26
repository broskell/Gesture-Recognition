"""Custom exceptions module for HandGesture Studio.

Provides descriptive exception hierarchies for camera, configuration, model,
and inference failures.
"""

class HandGestureException(Exception):
    """Base exception for all HandGesture Studio errors."""
    pass


class CameraException(HandGestureException):
    """Raised when there is an issue with webcam access, capture, or permission."""
    pass


class ConfigurationException(HandGestureException):
    """Raised when application configurations or settings are missing or malformed."""
    pass


class YAMLParseException(ConfigurationException):
    """Raised specifically when loading or parsing models/gestures.yaml fails."""
    pass


class InferenceException(HandGestureException):
    """Raised when MediaPipe hand tracker fails or encounters unexpected input."""
    pass
