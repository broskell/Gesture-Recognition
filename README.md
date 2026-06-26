# HandGesture Studio 🖐️

An educational, production-quality, offline-first hand gesture recognition system built using Python, OpenCV, MediaPipe, NumPy, and Tkinter.

HandGesture Studio is designed to show how computer vision pipeline architectures, feature extraction, and custom rule-based classification models work, making it perfect for students, developers, and researchers.

---

## Key Features

- **100% Offline Inference:** Runs entirely on your local machine. No external cloud APIs, internet connections, or hidden backend servers required.
- **Declarative Custom Gesture Engine:** Add or modify gestures by editing only one configuration file (`models/gestures.yaml`). No Python code modification needed!
- **Robust Feature Extraction:** Rotation-invariant and scale-invariant mathematical models that analyze joint angles, hand rotation, and relative distances.
- **Premium Dark-Theme GUI:** Sleek desktop dashboard built with Tkinter featuring responsive camera displays, geometric visualizers, and dataset recorders.
- **Educational Explainer Engine:** Enabling "Explain Mode" prints the complete logic flow and rule matching status directly to the terminal when a gesture is recognized.
- **Dataset Recorder:** Record gesture landmarks to JSON formatted datasets, laying the groundwork for training your own custom machine learning classifiers.

---

## Folder Structure

```text
GestureRecognition/
├── README.md               # Main project handbook
├── LICENSE                 # Open-source MIT License
├── requirements.txt        # Package dependencies
├── CHANGELOG.md            # Version change history
├── CONTRIBUTING.md         # Open-source contribution guide
├── models/
│   └── gestures.yaml       # Declarative rules database for gestures
├── docs/                   # Detailed educational documentation manuals
│   ├── 01_Project_Overview.md
│   ├── 02_System_Architecture.md
│   ├── 03_Data_Flow.md
│   ├── 04_MediaPipe_Explanation.md
│   ├── 05_Gesture_Math.md
│   ├── 06_Adding_New_Gestures.md
│   ├── 07_Debug_Mode.md
│   ├── 08_Explain_Mode.md
│   └── 09_Project_Extensions.md
├── logs/                   # System runtime log files
│   └── gesture.log
├── datasets/               # Output folder for recorded datasets
├── screenshots/            # Output folder for captured screenshot frames
├── tests/                  # Automated unit test suite
│   ├── test_math.py
│   ├── test_loader.py
│   └── test_classifier.py
└── src/                    # Source code directory
    ├── main.py             # Entry point
    ├── config.py           # Configuration parameters
    ├── constants.py        # Mappings, landmark indexes, colors
    ├── exceptions.py       # Custom exception hierarchies
    ├── logger.py           # Stream and file logger configuration
    ├── utils.py            # Low-level mathematical helpers & recorders
    ├── camera.py           # Threaded OpenCV camera manager
    ├── hand_detector.py    # MediaPipe hand detector wrapper
    ├── feature_extractor.py# Landmark translation into high-level features
    ├── gesture_loader.py   # YAML gesture database parser
    ├── gesture_classifier.py# Rule-based decision evaluation engine
    ├── drawing.py          # Skeleton & text overlay drawing module
    └── gui.py              # Tkinter graphical interface
```

---

## Installation & Running

### Prerequisites

- Python 3.11 or higher
- A working webcam

### Steps

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/broskell/Gesture-Recognition.git
   cd "Gesture Recognition"
   ```

2. **Create and Activate a Virtual Environment:**
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the Application:**
   ```bash
   python src/main.py
   ```

5. **Run the Automated Tests:**
   ```bash
   python -m unittest discover -s tests
   ```

---

## Detailed Manuals (Documentation Index)

To understand the mathematics, architecture, and pipeline under the hood, read the comprehensive documentation guides:

1. **[Project Overview](docs/01_Project_Overview.md):** The high-level vision, offline capabilities, and design decisions.
2. **[System Architecture](docs/02_System_Architecture.md):** The decoupled pipeline architecture, class relationships, and thread separation.
3. **[Data Flow](docs/03_Data_Flow.md):** Trace how a raw video frame transitions into a labeled gesture on screen.
4. **[MediaPipe Explained](docs/04_MediaPipe_Explanation.md):** The 21 joint landmark system, topology maps, and model details.
5. **[Gesture Math](docs/05_Gesture_Math.md):** The trigonometric equations behind joint angles, hand scale normalization, and orientation angles.
6. **[Adding Custom Gestures](docs/06_Adding_New_Gestures.md):** A step-by-step tutorial on expanding the system with new YAML rules.
7. **[Debug Mode Guide](docs/07_Debug_Mode.md):** How to inspect joint angles, frametimes, and hardware footprints in real-time.
8. **[Explain Mode Handbook](docs/08_Explain_Mode.md):** An overview of the explainer log engine output.
9. **[Project Extensions](docs/09_Project_Extensions.md):** Ideas and designs for virtual mouse controls, sign language translators, and air drawing.

---

## Performance & Optimization

HandGesture Studio is optimized for CPU inference:
- **Threaded Frame Capture:** Frame reading is offloaded from the GUI main thread, maintaining UI frame rates even during heavy CPU load.
- **Scale-Invariant Math:** All heuristics use normalized coordinates and Euclidean joint scale ratios, meaning calculations are extremely fast and require zero deep learning parameters.
- **Memory Reuse:** Coordinates, skeletons, and frames are updated in place or copied thread-safely without memory leaks.

---

## Credits & License

- **MediaPipe Hands:** Developed by Google, offering state-of-the-art hand tracking.
- **Contributors:** Open-source software community.

Distributed under the **MIT License**. See `LICENSE` for details.
