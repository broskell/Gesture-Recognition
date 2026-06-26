# 06. Adding New Gestures

One of the core features of HandGesture Studio is its declarative, extensible gesture system. You can add new gestures to the system **without writing a single line of Python code**.

All gestures are loaded from the file: `models/gestures.yaml`.

---

## Step-by-Step Tutorial: Adding the "Spock Sign"

The vulcan "Spock" salute consists of:
- Thumb: OPEN
- Index: OPEN
- Middle: OPEN
- Ring: OPEN
- Pinky: OPEN
- Distance: The index and middle fingers are close together, the ring and pinky are close together, but there is a gap between the middle and ring fingers.

To add this gesture, append the following block to `models/gestures.yaml`:

```yaml
- name: "Spock Salute"
  finger_states:
    thumb: OPEN
    index: OPEN
    middle: OPEN
    ring: OPEN
    pinky: OPEN
  distance_constraints:
    # Index (8) and Middle (12) tips are close together
    - joint_a: 8
      joint_b: 12
      operator: less_than
      threshold: 0.28
    # Ring (16) and Pinky (20) tips are close together
    - joint_a: 16
      joint_b: 20
      operator: less_than
      threshold: 0.28
    # Middle (12) and Ring (16) tips are spread apart
    - joint_a: 12
      joint_b: 16
      operator: greater_than
      threshold: 0.45
```

Save the file and restart the application. The Spock Salute will immediately load and resolve in real-time!

---

## Reference Guide

### 1. Finger States
You must define the state of all 5 fingers. The allowed values are:
- `OPEN` (Finger extended)
- `CLOSED` (Finger curled)
- `ANY` (State is ignored during matches)

```yaml
finger_states:
  thumb: OPEN
  index: CLOSED
  middle: CLOSED
  ring: CLOSED
  pinky: CLOSED
```

### 2. Distance Constraints (Optional)
Compares the distance between two landmarks. The distance is normalized by the palm size (Wrist to Middle Knuckle).
- `joint_a`: Landmark ID (0-20)
- `joint_b`: Landmark ID (0-20)
- `operator`: `less_than` | `greater_than`
- `threshold`: Scale ratio float (e.g. `0.25` is 25% of the hand palm width)

### 3. Orientation Constraints (Optional)
Compares joint coordinates relative to each other along the X (horizontal) or Y (vertical) axis.
- `joint_a`: Landmark ID (0-20)
- `joint_b`: Landmark ID (0-20)
- `axis`: `x` | `y`
- `operator`: `less_than` (A is left of/above B) | `greater_than` (A is right of/below B)
- *Note: Y increases downwards in screen coordinate space.*
