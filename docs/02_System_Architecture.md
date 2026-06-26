# 02. System Architecture

## Architecture Diagram

The pipeline decouples frame capture, neural network landmark regression, geometric feature parsing, classification, and GUI rendering:

```mermaid
graph TD
    A[Webcam Hardware] -->|BGR Frame| B(CameraManager Thread)
    B -->|Thread-safe Frame Copy| C(GUI Update Loop)
    C -->|RGB Conversion| D(HandDetector / MediaPipe)
    D -->|21 Normalized Landmarks| E(FeatureExtractor)
    E -->|Computed HandFeatures| F(RuleBasedGestureClassifier)
    G[gestures.yaml Database] -->|Parses GestureDefinitions| H(GestureLoader)
    H -->|Configurations| F
    F -->|ClassificationResult| I(DrawingEngine)
    F -->|Metrics / Explanation| J(Tkinter GUI Cards)
    I -->|Skeleton Overlays| K(Tkinter Camera Canvas)
    K -->|Displays output| L[User Monitor]
```

---

## Class Relationships & Decoupling

Here is the structural design of the core Python modules:

- **`CameraManager` (camera.py):** Operates on a dedicated background thread (`daemon=True`). It retrieves frames continuously using OpenCV and maintains a local frame copy protected by a thread lock. The main GUI thread queries this copy using `.read()`. This prevents camera frame capture delays from lagging the interface.
- **`HandDetector` (hand_detector.py):** Strictly wraps MediaPipe Hands. It is given a BGR frame, converts it to RGB, runs inference, and parses the hand landmarks. It returns a collection of `HandResult` objects. It contains no display code.
- **`FeatureExtractor` (feature_extractor.py):** Takes a `HandResult` and translates the coordinates into scale-invariant features (ratios of Euclidean distances, angular bends, and hand tilt). This acts as an isolation layer between MediaPipe and the classifier.
- **`RuleBasedGestureClassifier` (gesture_classifier.py):** Takes `HandFeatures` and evaluates them against the definitions loaded from YAML.
- **`DrawingEngine` (drawing.py):** Contains utility drawing functions. It receives the frame, raw coordinates, and the classification result, and applies the colored skeleton and tags directly onto the frame matrix.
- **`HandGestureStudioApp` (gui.py):** The master orchestrator. It manages the Tkinter window lifecycle, buttons, and settings, and drives the frame capture clock using Tkinter's `.after()` method.
