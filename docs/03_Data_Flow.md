# 03. Data Flow Guide

This document traces the path of a single camera frame from capture to display.

---

## The 9-Stage Frame Cycle

Every frame goes through the following synchronous processing pipeline inside the application loop:

### 1. Webcam opens
On clicking **Start Webcam**, `CameraManager` initiates OpenCV's `cv2.VideoCapture` device handle. It spawns a daemon update thread that runs continuously.

### 2. Frame Captured
The camera hardware captures a BGR frame and writes it into OpenCV buffer memory. The background thread reads it, clones it, and locks it.

### 3. RGB Conversion
In the GUI thread, the frame is fetched via `camera_manager.read()`. It is cloned, and `HandDetector` converts the BGR matrix to RGB (`cv2.cvtColor`).

### 4. MediaPipe Inference
The RGB matrix is passed to `self._hands.process(rgb_frame)`. MediaPipe's hand tracking model runs landmark regression to output hand bounding boxes, landmark matrices, and handedness classifications.

### 5. Landmark Extraction
`HandDetector` retrieves the coordinates of the 21 landmarks. It maps normalized coordinates (0.0 to 1.0) into pixel coordinates based on the camera resolution. It also computes the palm center and hand scale factor.

### 6. Feature Calculation
`FeatureExtractor` converts the coordinate points into:
- Joint angles at the knuckles (IP/PIP joints).
- Ratios of distances relative to palm scale (scale invariance).
- Hand tilt rotation angle.
- Finger open/closed states.

### 7. Gesture Classification
`RuleBasedGestureClassifier` compares these values against the parsed database from `gestures.yaml`:
- It tests if the finger states match the definition.
- It validates distance constraints (e.g. index tip close to thumb tip).
- It checks orientation alignments.
- It returns the closest matching gesture name and the percentage confidence score.

### 8. Visualization
`DrawingEngine` overlays:
- Hand skeletons, links, and joints onto the original frame.
- Text labels (handedness, gesture name, confidence, active modes).
- A top status bar indicating FPS and inference latency.

### 9. Loop Repeats
The GUI thread converts the BGR frame to a Tkinter-compatible PhotoImage and displays it on the canvas. The loop schedules itself to repeat in 15 milliseconds (`root.after(15, loop)`).
