# 09. Future Extensions Guide

HandGesture Studio is designed to be a foundation. The clean separation of feature extraction and classification interfaces makes it easy to extend the project into interactive applications.

Here are some suggested expansion projects:

---

## 1. Virtual Mouse (Hand Cursor Control)
- **Concept:** Map the coordinate of the Index Finger Tip (8) directly to the system cursor.
- **Implementation:**
  - Scale the normalized coordinates of joint 8 to match screen width and height (e.g. using `pyautogui`).
  - Read coordinate changes to move the mouse cursor.
  - Define a "Pinch" gesture (Thumb tip and Index tip touching) to trigger mouse clicks.

---

## 2. Presentation Controller
- **Concept:** Control PowerPoint or Google Slides presentations using swipe gestures.
- **Implementation:**
  - Track the horizontal coordinates of the palm center over multiple frames.
  - If the palm center moves rapidly left or right, trigger keyboard simulation presses for `Left Arrow` or `Right Arrow` (using `pyautogui` or `pynput`).

---

## 3. Air Drawing (Whiteboard Painting)
- **Concept:** Draw lines on the video frame using your finger.
- **Implementation:**
  - Recognize the "Point" gesture (Index OPEN, all others CLOSED).
  - When in pointing state, append the pixel coordinates of the Index Tip (8) to a canvas queue.
  - Draw connecting lines between the coordinate points in the queue on each frame.
  - Clear the queue when another gesture (e.g. Fist) is recognized.

---

## 4. Volume & Media Control
- **Concept:** Adjust system volume using a virtual knob gesture.
- **Implementation:**
  - Detect the "Pinch" or "OK" gesture.
  - Compute the distance between Thumb Tip (4) and Index Tip (8).
  - Map this distance directly to system audio settings (using `ctypes` or `pycaw` on Windows). Wider pinch raises volume; pinching close lowers it.

---

## 5. Machine Learning Integration
- **Concept:** Train a neural network (e.g. Multi-Layer Perceptron) using the recorded landmarks in `datasets/`.
- **Implementation:**
  - Feed the saved JSON files into a Pandas DataFrame.
  - Train an MLP or SVM classifier in PyTorch/Scikit-Learn.
  - Export the model weights and load them in a custom classifier class inside `src/`.
