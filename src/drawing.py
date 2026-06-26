"""Drawing and visualization module for HandGesture Studio.

Renders skeletal joints, connection bones, bounding boxes, and gesture labels
onto OpenCV video frames.
"""

import cv2
from typing import List, Tuple, Dict
from src.constants import (
    HAND_CONNECTIONS, COLOR_WRIST, COLOR_JOINTS, COLOR_BONES,
    COLOR_BOX, COLOR_TEXT, COLOR_LEFT_HAND, COLOR_RIGHT_HAND,
    LANDMARK_NAMES
)
from src.hand_detector import HandResult
from src.gesture_classifier import ClassificationResult


class DrawingEngine:
    """Renders overlays, annotations, and statistics onto the frame thread-safely."""

    @staticmethod
    def draw_hand(
        frame: cv2.Mat,
        hand: HandResult,
        classification: ClassificationResult,
        draw_bbox: bool = True,
        draw_labels: bool = True,
        draw_indices: bool = False
    ) -> None:
        """Renders skeleton connections, landmarks, bounding boxes, and label info.

        Args:
            frame: OpenCV image frame (BGR format) to draw on.
            hand: The HandResult data structure.
            classification: ClassificationResult for the hand.
            draw_bbox: If True, renders the bounding box rectangle.
            draw_labels: If True, displays gesture name, confidence, and handedness.
            draw_indices: If True, draws landmark index numbers beside joints.
        """
        pixel_landmarks = hand.pixel_landmarks

        # 1. Draw Connection Bones
        for start_idx, end_idx in HAND_CONNECTIONS:
            if start_idx < len(pixel_landmarks) and end_idx < len(pixel_landmarks):
                cv2.line(
                    frame,
                    pixel_landmarks[start_idx],
                    pixel_landmarks[end_idx],
                    COLOR_BONES,
                    2,
                    cv2.LINE_AA
                )

        # 2. Draw Joints (Landmarks)
        for idx, pt in enumerate(pixel_landmarks):
            color = COLOR_WRIST if idx == 0 else COLOR_JOINTS
            radius = 6 if idx == 0 else 4
            cv2.circle(frame, pt, radius, color, -1, cv2.LINE_AA)
            
            # Optionally draw joint numbers for debugging / learning
            if draw_indices:
                cv2.putText(
                    frame,
                    str(idx),
                    (pt[0] + 5, pt[1] - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.35,
                    COLOR_TEXT,
                    1,
                    cv2.LINE_AA
                )

        # 3. Draw Bounding Box
        xmin, ymin, width, height = hand.bbox
        if draw_bbox:
            color = COLOR_RIGHT_HAND if hand.handedness == "Right" else COLOR_LEFT_HAND
            cv2.rectangle(
                frame,
                (xmin, ymin),
                (xmin + width, ymin + height),
                color,
                2,
                cv2.LINE_AA
            )

        # 4. Draw Overlay Labels
        if draw_labels:
            # Pick color based on handedness
            text_color = COLOR_RIGHT_HAND if hand.handedness == "Right" else COLOR_LEFT_HAND
            
            # Text layout parameters
            # Position text above the bounding box, or inside if too high
            label_y = ymin - 10 if ymin - 10 > 25 else ymin + 25
            
            # Format text: "Handedness: Gesture (Conf%)"
            label = f"{hand.handedness} Hand: {classification.name} ({classification.confidence:.0f}%)"
            
            # Draw shadow for readability
            cv2.putText(
                frame,
                label,
                (xmin + 1, label_y + 1),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 0),
                2,
                cv2.LINE_AA
            )
            cv2.putText(
                frame,
                label,
                (xmin, label_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                text_color,
                2,
                cv2.LINE_AA
            )

    @staticmethod
    def draw_status_bar(
        frame: cv2.Mat,
        fps: float,
        inference_time_ms: float,
        explain_active: bool = False,
        debug_active: bool = False
    ) -> None:
        """Draws top status bar containing camera FPS, latency, and active modes.

        Args:
            frame: OpenCV image frame.
            fps: Current application rendering speed.
            inference_time_ms: Duration of MediaPipe tracking + Classification.
            explain_active: If True, indicates Explain Mode is printing.
            debug_active: If True, indicates Debug Mode overlay is on.
        """
        # Drawing background bar at the top
        cv2.rectangle(frame, (0, 0), (frame.shape[1], 35), (20, 20, 20), -1)
        
        status_text = f"FPS: {fps:.1f} | Latency: {inference_time_ms:.1f}ms"
        if explain_active:
            status_text += " | [EXPLAIN ON]"
        if debug_active:
            status_text += " | [DEBUG ON]"
            
        cv2.putText(
            frame,
            status_text,
            (10, 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            COLOR_TEXT,
            1,
            cv2.LINE_AA
        )
