"""Hand detection and landmark extraction module for HandGesture Studio.

Wraps MediaPipe Hands. Extracts landmarks, handedness, confidence, bounding boxes,
and hand scale parameters.
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional
import cv2
import mediapipe as mp
from src.logger import logger
from src.exceptions import InferenceException
from src.config import DetectorConfig
from src.utils import calculate_distance


@dataclass
class HandResult:
    """Contains all extracted features and metrics for a single detected hand."""
    landmarks: List[Tuple[float, float, float]]  # Raw normalized coordinates (x, y, z) [0.0 - 1.0]
    pixel_landmarks: List[Tuple[int, int]]       # Coordinates mapped to frame pixels (x, y)
    handedness: str                             # "Left" or "Right"
    confidence: float                           # MediaPipe handedness confidence classification
    bbox: Tuple[int, int, int, int]             # Bounding box as (xmin, ymin, width, height) in pixels
    palm_center: Tuple[float, float, float]     # Center point coordinates of the palm
    palm_size: float                            # Normalized scale parameter (wrist to middle MCP)


class HandDetector:
    """Interfaces with MediaPipe Hands to detect and model hands in a video frame."""

    def __init__(self, config: DetectorConfig) -> None:
        """Initializes the MediaPipe Hands solution.

        Args:
            config: Configuration settings for hand detection thresholds.
        """
        self.config = config
        self._mp_hands = mp.solutions.hands
        
        try:
            self._hands = self._mp_hands.Hands(
                static_image_mode=self.config.static_image_mode,
                max_num_hands=self.config.max_num_hands,
                model_complexity=self.config.model_complexity,
                min_detection_confidence=self.config.min_detection_confidence,
                min_tracking_confidence=self.config.min_tracking_confidence
            )
            logger.info("MediaPipe Hands pipeline initialized successfully.")
        except Exception as error:
            logger.error(f"Failed to initialize MediaPipe Hands: {error}")
            raise InferenceException(f"MediaPipe initialization failed: {error}")

    def detect(self, frame: cv2.Mat) -> List[HandResult]:
        """Processes an image frame to detect hands and extract landmark statistics.

        Args:
            frame: OpenCV image frame (BGR format).

        Returns:
            List[HandResult]: List of results for each detected hand.
        """
        # Convert BGR frame to RGB for MediaPipe inference
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        try:
            results = self._hands.process(rgb_frame)
        except Exception as error:
            logger.error(f"MediaPipe inference failed: {error}")
            raise InferenceException(f"MediaPipe processing error: {error}")

        hand_results: List[HandResult] = []
        
        if not results.multi_hand_landmarks:
            return hand_results

        frame_height, frame_width = frame.shape[:2]

        for hand_landmarks, handedness_info in zip(
            results.multi_hand_landmarks, results.multi_handedness
        ):
            # Extract raw normalized landmarks
            landmarks: List[Tuple[float, float, float]] = []
            pixel_landmarks: List[Tuple[int, int]] = []
            
            x_pixel_coords = []
            y_pixel_coords = []

            for landmark in hand_landmarks.landmark:
                landmarks.append((landmark.x, landmark.y, landmark.z))
                
                # Project to pixel coordinates
                px = int(landmark.x * frame_width)
                py = int(landmark.y * frame_height)
                pixel_landmarks.append((px, py))
                
                x_pixel_coords.append(px)
                y_pixel_coords.append(py)

            # Compute bounding box with clipping to image boundaries
            xmin = max(0, min(x_pixel_coords))
            ymin = max(0, min(y_pixel_coords))
            xmax = min(frame_width - 1, max(x_pixel_coords))
            ymax = min(frame_height - 1, max(y_pixel_coords))
            bbox = (xmin, ymin, xmax - xmin, ymax - ymin)

            # Determine Handedness & Classification Confidence
            # Note: MediaPipe returns the opposite label due to camera mirror projection
            handedness_label = handedness_info.classification[0].label
            confidence = handedness_info.classification[0].score

            # Calculate Palm Size (Normalizing scale factor: Wrist (0) to Middle Finger MCP (9))
            wrist_landmark = landmarks[0]
            middle_mcp_landmark = landmarks[9]
            palm_size = calculate_distance(wrist_landmark, middle_mcp_landmark, use_3d=True)
            # Avoid division by zero
            if palm_size <= 0:
                palm_size = 0.001

            # Calculate Palm Center (Average of wrist 0, index MCP 5, middle MCP 9, pinky MCP 17)
            pts = [landmarks[0], landmarks[5], landmarks[9], landmarks[17]]
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            cz = sum(p[2] for p in pts) / len(pts)
            palm_center = (cx, cy, cz)

            hand_results.append(HandResult(
                landmarks=landmarks,
                pixel_landmarks=pixel_landmarks,
                handedness=handedness_label,
                confidence=confidence,
                bbox=bbox,
                palm_center=palm_center,
                palm_size=palm_size
            ))

        return hand_results

    def close(self) -> None:
        """Releases the underlying MediaPipe resource handles."""
        try:
            self._hands.close()
            logger.info("MediaPipe detector closed.")
        except Exception as error:
            logger.error(f"Error closing MediaPipe detector: {error}")
