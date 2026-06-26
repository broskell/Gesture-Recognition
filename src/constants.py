"""Constants definition module for HandGesture Studio.

Contains MediaPipe landmark indices, connection maps, UI colors, and window sizes.
"""

from typing import Dict, List, Tuple

# MediaPipe Hand Landmarks Indexes
WRIST: int = 0

# Thumb
THUMB_CMC: int = 1
THUMB_MCP: int = 2
THUMB_IP: int = 3
THUMB_TIP: int = 4

# Index Finger
INDEX_MCP: int = 5
INDEX_PIP: int = 6
INDEX_DIP: int = 7
INDEX_TIP: int = 8

# Middle Finger
MIDDLE_MCP: int = 9
MIDDLE_PIP: int = 10
MIDDLE_DIP: int = 11
MIDDLE_TIP: int = 12

# Ring Finger
RING_MCP: int = 13
RING_PIP: int = 14
RING_DIP: int = 15
RING_TIP: int = 16

# Pinky Finger
PINKY_MCP: int = 17
PINKY_PIP: int = 18
PINKY_DIP: int = 19
PINKY_TIP: int = 20

# Finger Index Maps for classification loop
FINGER_TIPS: List[int] = [THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
FINGER_MCPS: List[int] = [THUMB_MCP, INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP]
FINGER_NAMES: List[str] = ["thumb", "index", "middle", "ring", "pinky"]

# Mapping of index to landmark name for Debug Mode
LANDMARK_NAMES: Dict[int, str] = {
    WRIST: "WRIST",
    THUMB_CMC: "THUMB_CMC", THUMB_MCP: "THUMB_MCP", THUMB_IP: "THUMB_IP", THUMB_TIP: "THUMB_TIP",
    INDEX_MCP: "INDEX_MCP", INDEX_PIP: "INDEX_PIP", INDEX_DIP: "INDEX_DIP", INDEX_TIP: "INDEX_TIP",
    MIDDLE_MCP: "MIDDLE_MCP", MIDDLE_PIP: "MIDDLE_PIP", MIDDLE_DIP: "MIDDLE_DIP", MIDDLE_TIP: "MIDDLE_TIP",
    RING_MCP: "RING_MCP", RING_PIP: "RING_PIP", RING_DIP: "RING_DIP", RING_TIP: "RING_TIP",
    PINKY_MCP: "PINKY_MCP", PINKY_PIP: "PINKY_PIP", PINKY_DIP: "PINKY_DIP", PINKY_TIP: "PINKY_TIP"
}

# MediaPipe Hand Connections (list of tuples representing connected joints)
HAND_CONNECTIONS: List[Tuple[int, int]] = [
    # Palm base
    (WRIST, THUMB_CMC),
    (THUMB_CMC, THUMB_MCP),
    (WRIST, INDEX_MCP),
    (INDEX_MCP, MIDDLE_MCP),
    (MIDDLE_MCP, RING_MCP),
    (RING_MCP, PINKY_MCP),
    (WRIST, PINKY_MCP),
    
    # Thumb
    (THUMB_MCP, THUMB_IP),
    (THUMB_IP, THUMB_TIP),
    
    # Index
    (INDEX_MCP, INDEX_PIP),
    (INDEX_PIP, INDEX_DIP),
    (INDEX_DIP, INDEX_TIP),
    
    # Middle
    (MIDDLE_MCP, MIDDLE_PIP),
    (MIDDLE_PIP, MIDDLE_DIP),
    (MIDDLE_DIP, MIDDLE_TIP),
    
    # Ring
    (RING_MCP, RING_PIP),
    (RING_PIP, RING_DIP),
    (RING_DIP, RING_TIP),
    
    # Pinky
    (PINKY_MCP, PINKY_PIP),
    (PINKY_PIP, PINKY_DIP),
    (PINKY_DIP, PINKY_TIP),
]

# Drawing Colors (BGR format for OpenCV)
COLOR_WRIST: Tuple[int, int, int] = (0, 0, 255)       # Red
COLOR_JOINTS: Tuple[int, int, int] = (255, 0, 255)    # Magenta
COLOR_BONES: Tuple[int, int, int] = (0, 255, 255)     # Yellow
COLOR_BOX: Tuple[int, int, int] = (0, 255, 0)         # Green
COLOR_TEXT: Tuple[int, int, int] = (255, 255, 255)    # White
COLOR_LEFT_HAND: Tuple[int, int, int] = (255, 127, 0) # Cyan-blue
COLOR_RIGHT_HAND: Tuple[int, int, int] = (0, 127, 255)# Orange

# GUI Palette (HEX format for Tkinter)
THEME_BACKGROUND: str = "#121212"
THEME_SURFACE: str = "#1E1E1E"
THEME_PRIMARY: str = "#BB86FC"
THEME_SECONDARY: str = "#03DAC6"
THEME_TEXT: str = "#E1E1E1"
THEME_TEXT_MUTED: str = "#888888"
THEME_ERROR: str = "#CF6679"
THEME_CARD_BG: str = "#252525"
