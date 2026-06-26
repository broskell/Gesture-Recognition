# 04. MediaPipe Hands Explained

## How MediaPipe Hands Works

Google's MediaPipe Hands is an offline ML pipeline. It employs two models under the hood:
1. **Palm Detector (BlazePalm):** A lightweight single-shot detector that locates hands within the full image and computes a bounding box.
2. **Hand Landmark Model:** Processes the cropped hand image region and returns 21 3D coordinates representing knuckle joints and fingertips.

Using a palm detector first prevents the landmark model from wasting computation scan cycles across areas of the image where no hands exist.

---

## 21 Landmark Topology Map

Below is the standard landmark mapping of the 21 hand joints returned by MediaPipe:

```text
          8 (Index Tip)    12 (Middle Tip)   16 (Ring Tip)    20 (Pinky Tip)
          |                     |                  |                |
          7 (Index DIP)    11 (Middle DIP)   15 (Ring DIP)    19 (Pinky DIP)
          |                     |                  |                |
          6 (Index PIP)    10 (Middle PIP)   14 (Ring PIP)    18 (Pinky PIP)
          |                     |                  |                |
    4  -- 5 (Index MCP)     9 (Middle MCP)   13 (Ring MCP)    17 (Pinky MCP)
  (Tip)  /
    |   /
    3 (IP)
    |  /
    2 (MCP)
    | /
    1 (CMC)
    |/
    0 (WRIST)
```

### Landmark Groupings:

- **Wrist:** `0`
- **Thumb:** `1` (CMC), `2` (MCP), `3` (IP), `4` (Tip)
- **Index Finger:** `5` (MCP), `6` (PIP), `7` (DIP), `8` (Tip)
- **Middle Finger:** `9` (MCP), `10` (PIP), `11` (DIP), `12` (Tip)
- **Ring Finger:** `13` (MCP), `14` (PIP), `15` (DIP), `16` (Tip)
- **Pinky Finger:** `17` (MCP), `18` (PIP), `19` (DIP), `20` (Tip)

*Note: MCP = Metacarpophalangeal (Knuckle), PIP = Proximal Interphalangeal (Middle Joint), DIP = Distal Interphalangeal (Top Joint), IP = Interphalangeal (Thumb Middle Joint).*
