# 08. Explain Mode

Explain Mode is a core educational component of HandGesture Studio, built to make computer vision classification transparent and accessible.

---

## How to Trigger Explain Mode

There are two ways to activate Explain Mode:
1. **Interactive Log (Auto-Explain):** Check the "Explain Mode (E)" checkbox in the GUI. The program will print audits continuously in your terminal.
2. **On-Demand Print:** Press the **E** key on your keyboard while the webcam stream is active. It will print a single, formatted snapshot audit of the current frame state to your terminal.

---

## Audit Output Example

When triggered, the terminal displays the following audit details:

```text
==================================================
EXPLAIN MODE GESTURE AUDIT (Hand Index: 0)
Handedness: Right (MediaPipe Conf: 97.4%)
Scale/Palm Size: 0.1824
Hand Rotation: -12.4 degrees
Classification Decision: 'Peace' (100%)
--------------------------------------------------
FINGER STATES:
  - Thumb:  CLOSED (Joint Angle: 84.1°)
  - Index:  OPEN   (Joint Angle: 168.2°)
  - Middle: OPEN   (Joint Angle: 172.9°)
  - Ring:   CLOSED (Joint Angle: 54.3°)
  - Pinky:  CLOSED (Joint Angle: 48.7°)

RULE ENGINE AUDIT:
Result: SUCCESS. Matched 5/5 rules.
  [✓] Finger state: thumb is CLOSED (Actual: CLOSED)
  [✓] Finger state: index is OPEN (Actual: OPEN)
  [✓] Finger state: middle is OPEN (Actual: OPEN)
  [✓] Finger state: ring is CLOSED (Actual: CLOSED)
  [✓] Finger state: pinky is CLOSED (Actual: CLOSED)
==================================================
```

If a custom gesture is being built and is failing, the audit log shows exactly which constraint failed:

```text
RULE ENGINE AUDIT:
Result: FAILED to match any gesture definition.
Failed constraints catalog:
  [✗] Distance between joint 4 and 8 is 0.85 (Rule: < 0.25)
```

This diagnostic audit allows developers to tune thresholds in `models/gestures.yaml` dynamically!
