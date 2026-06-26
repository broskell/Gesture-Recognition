"""Feature extraction module for HandGesture Studio.

Translates raw hand landmark coordinates into scale-invariant features:
finger states (OPEN/CLOSED), joint angles, hand rotation, and normalized distances.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import math
from src.constants import (
    WRIST, FINGER_NAMES, FINGER_TIPS, FINGER_MCPS,
    THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP,
    THUMB_IP, THUMB_MCP, THUMB_CMC,
    INDEX_PIP, INDEX_MCP, MIDDLE_PIP, MIDDLE_MCP,
    RING_PIP, RING_MCP, PINKY_PIP, PINKY_MCP
)
from src.hand_detector import HandResult
from src.utils import calculate_distance, calculate_angle


@dataclass
class HandFeatures:
    """Represents the structured mathematical features extracted from a hand."""
    finger_states: Dict[str, str]        # "thumb", "index", etc. -> "OPEN" or "CLOSED"
    finger_angles: Dict[str, float]      # Angles at PIP / IP joints in degrees
    normalized_distances: Dict[str, float]# Key-value pairs (e.g., "4-8" -> distance ratio)
    hand_rotation: float                 # Rotation angle in degrees relative to vertical (upright=0)
    palm_size: float                     # Reference palm size (wrist to middle MCP)
    handedness: str                      # "Left" or "Right"
    raw_landmarks: List[Tuple[float, float, float]]


class FeatureExtractor:
    """Extracts high-level spatial and angular features from raw hand landmarks."""

    @staticmethod
    def extract(hand: HandResult) -> HandFeatures:
        """Processes a HandResult to compute scale-invariant features.

        Args:
            hand: The HandResult from HandDetector.

        Returns:
            HandFeatures: The calculated features.
        """
        landmarks = hand.landmarks
        palm_size = hand.palm_size
        
        # 1. Compute Joint Angles (in degrees)
        # We calculate the angle at the primary joint for each finger to check if bent
        finger_angles = {
            "thumb": calculate_angle(landmarks[THUMB_TIP], landmarks[THUMB_IP], landmarks[THUMB_MCP]),
            "index": calculate_angle(landmarks[INDEX_TIP], landmarks[INDEX_PIP], landmarks[INDEX_MCP]),
            "middle": calculate_angle(landmarks[MIDDLE_TIP], landmarks[MIDDLE_PIP], landmarks[MIDDLE_MCP]),
            "ring": calculate_angle(landmarks[RING_TIP], landmarks[RING_PIP], landmarks[RING_MCP]),
            "pinky": calculate_angle(landmarks[PINKY_TIP], landmarks[PINKY_PIP], landmarks[PINKY_MCP])
        }

        # 2. Determine Finger OPEN/CLOSED States
        # Heuristics are rotation-invariant by comparing distances relative to knuckles
        finger_states: Dict[str, str] = {}
        
        # Thumb heuristic: check distance from thumb tip (4) to index MCP (5)
        # normalized by hand palm size. If extended, the distance is large.
        thumb_tip_to_index_mcp = calculate_distance(landmarks[THUMB_TIP], landmarks[INDEX_MCP]) / palm_size
        thumb_tip_to_thumb_mcp = calculate_distance(landmarks[THUMB_TIP], landmarks[THUMB_MCP]) / palm_size
        
        # If the thumb is extended sideways, it is far from index knuckle (5) and thumb knuckle (2)
        # Also IP angle is relatively straight
        if thumb_tip_to_index_mcp > 0.65 and thumb_tip_to_thumb_mcp > 0.55:
            finger_states["thumb"] = "OPEN"
        else:
            finger_states["thumb"] = "CLOSED"

        # Index, Middle, Ring, Pinky heuristics:
        # A finger is open if its tip is further from its MCP joint than its PIP joint.
        # This holds true at any hand orientation because knuckles stay in place.
        mcp_pip_tip_indices = [
            ("index", INDEX_MCP, INDEX_PIP, INDEX_TIP),
            ("middle", MIDDLE_MCP, MIDDLE_PIP, MIDDLE_TIP),
            ("ring", RING_MCP, RING_PIP, RING_TIP),
            ("pinky", PINKY_MCP, PINKY_PIP, PINKY_TIP),
        ]

        for name, mcp, pip, tip in mcp_pip_tip_indices:
            dist_mcp_tip = calculate_distance(landmarks[mcp], landmarks[tip])
            dist_mcp_pip = calculate_distance(landmarks[mcp], landmarks[pip])
            
            # An extended finger tip is ~2x further from MCP than PIP is.
            # Curled finger tip comes very close to MCP (less than PIP).
            if dist_mcp_tip > dist_mcp_pip * 1.15:
                finger_states[name] = "OPEN"
            else:
                finger_states[name] = "CLOSED"

        # 3. Calculate Normalized Distances (tip-to-tip and tip-to-wrist)
        # Normalized by palm_size to ensure scale invariance.
        normalized_distances: Dict[str, float] = {}
        
        # Tip-to-tip distances
        tips = [THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
        for idx_a in range(len(tips)):
            for idx_b in range(idx_a + 1, len(tips)):
                joint_a = tips[idx_a]
                joint_b = tips[idx_b]
                dist = calculate_distance(landmarks[joint_a], landmarks[joint_b]) / palm_size
                normalized_distances[f"{joint_a}-{joint_b}"] = dist

        # Tip-to-wrist distances
        for tip in tips:
            dist = calculate_distance(landmarks[tip], landmarks[WRIST]) / palm_size
            normalized_distances[f"{WRIST}-{tip}"] = dist

        # 4. Calculate Hand Rotation Angle
        # Vector from Wrist (0) to Middle Finger MCP (9) represents the hand orientation
        wrist_pt = landmarks[WRIST]
        middle_mcp_pt = landmarks[MIDDLE_MCP]
        
        dx = middle_mcp_pt[0] - wrist_pt[0]
        # In image coordinates, Y increases downwards, so we negate dy to represent standard Y-up space
        dy = -(middle_mcp_pt[1] - wrist_pt[1])
        
        # Calculate angle in degrees relative to vertical (upward y-axis)
        # 0 is straight up, positive is tilt right (clockwise), negative is tilt left
        angle_rad = math.atan2(dx, dy)
        hand_rotation = math.degrees(angle_rad)

        return HandFeatures(
            finger_states=finger_states,
            finger_angles=finger_angles,
            normalized_distances=normalized_distances,
            hand_rotation=hand_rotation,
            palm_size=palm_size,
            handedness=hand.handedness,
            raw_landmarks=landmarks
        )
