# 07. Debug Mode

HandGesture Studio contains a built-in **Debug Mode** that can be toggled via the "Debug Overlay" checkbox in the GUI.

---

## What Debug Mode Enables

When Debug Mode is activated, the application renders structural telemetry overlays on top of the live video stream and exposes numeric data:

### 1. Canvas Telemetry Overlay
- **Bounding Boxes:** Draws a colored rectangle enclosing the extreme points of the hand. Left hand renders in cyan/blue, right hand in orange.
- **Landmark Indexes:** Overlays numbers (0 to 20) directly beside each knuckle joint and fingertip on the canvas. This is extremely helpful for verifying landmark indices when writing custom YAML gestures.
- **Top Status Bar:** Shows actual camera acquisition frame rates (FPS) and tracking latency in milliseconds.

### 2. Side Panel Hardware Analytics
The side widgets retrieve system diagnostics:
- **CPU Footprint:** Measures CPU resource utilization percentage.
- **Memory Footprint:** Tracks RAM consumption percentage.
- **Palm Scale:** Displays the calculated normalization factor ($S$).
- **Rotation:** Renders the computed tilt of the hand relative to standard upright positioning (in degrees).
- **Finger State & Angle Metrics:** Lists the angular bend of each finger in degrees (e.g. `165.4°` is open/straight, `45.2°` is closed/curled).
