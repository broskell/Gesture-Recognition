"""GUI management module for HandGesture Studio.

Implements a dark-themed Tkinter desktop interface with live camera feed panels,
control buttons, metrics display, debug logs, and dataset recording forms.
"""

import os
import time
import tkinter as tk
from tkinter import messagebox, filedialog
from pathlib import Path
from typing import Optional, List, Tuple, Dict
import cv2
from PIL import Image, ImageTk

from src.constants import (
    THEME_BACKGROUND, THEME_SURFACE, THEME_PRIMARY, THEME_SECONDARY,
    THEME_TEXT, THEME_TEXT_MUTED, THEME_ERROR, THEME_CARD_BG, LANDMARK_NAMES
)
from src.config import app_config
from src.camera import CameraManager
from src.hand_detector import HandDetector, HandResult
from src.feature_extractor import FeatureExtractor, HandFeatures
from src.gesture_classifier import RuleBasedGestureClassifier, ClassificationResult
from src.gesture_loader import GestureLoader
from src.drawing import DrawingEngine
from src.utils import get_system_metrics, save_dataset_sample


class HandGestureStudioApp:
    """The main Tkinter application class coordinating webcam threads and UI components."""

    def __init__(self, root: tk.Tk) -> None:
        """Initializes GUI windows, styles, widgets, and processing engines.

        Args:
            root: The root Tkinter window instance.
        """
        self.root = root
        self.root.title(app_config.ui.window_title)
        self.root.geometry(f"{app_config.ui.window_size[0]}x{app_config.ui.window_size[1]}")
        self.root.configure(bg=THEME_BACKGROUND)

        # Application state variables
        self.camera_manager: Optional[CameraManager] = None
        self.is_paused: bool = False
        self.last_inference_time_ms: float = 0.0
        self.frame_width: int = app_config.camera.target_width
        self.frame_height: int = app_config.camera.target_height
        
        # Load models
        self.gesture_definitions = GestureLoader.load_from_yaml(app_config.paths.model_config)
        self.detector = HandDetector(app_config.detector)
        self.classifier = RuleBasedGestureClassifier(self.gesture_definitions)

        # Build UI layout
        self._setup_styles()
        self._build_layout()
        
        # Bind keyboard shortcuts
        self.root.bind("<Key-e>", self._on_explain_key)
        self.root.bind("<Key-E>", self._on_explain_key)
        
        # Set window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

        # Clear canvas to display off state
        self._show_camera_off_screen()

        # Update system metrics loop (every 1.5 seconds)
        self._update_system_stats_loop()

    def _setup_styles(self) -> None:
        """Configures fonts and colors for standard widgets."""
        self.font_title = ("Segoe UI", 16, "bold")
        self.font_header = ("Segoe UI", 12, "bold")
        self.font_body = ("Segoe UI", 10)
        self.font_value = ("Segoe UI", 10, "bold")
        self.font_huge = ("Segoe UI", 26, "bold")

    def _build_layout(self) -> None:
        """Builds grid divisions and cards for Camera, Gesture state, Stats, and Datasets."""
        # Main Grid Structure
        self.root.columnconfigure(0, weight=2)  # Left column (Camera + Buttons)
        self.root.columnconfigure(1, weight=1)  # Right column (Side panel widgets)
        self.root.rowconfigure(0, weight=1)

        # Left Column Container
        left_frame = tk.Frame(self.root, bg=THEME_BACKGROUND, padx=15, pady=15)
        left_frame.grid(row=0, column=0, sticky="nsew")
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=4)  # Camera space
        left_frame.rowconfigure(1, weight=1)  # Control buttons

        # Camera Display Panel (Card border)
        camera_border = tk.Frame(left_frame, bg=THEME_SURFACE, bd=2, relief="flat")
        camera_border.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        camera_border.columnconfigure(0, weight=1)
        camera_border.rowconfigure(0, weight=1)

        self.camera_canvas = tk.Label(camera_border, bg="#080808")
        self.camera_canvas.grid(row=0, column=0, sticky="nsew")

        # Control Panel Widget
        controls_card = tk.Frame(left_frame, bg=THEME_SURFACE, padx=10, pady=10, bd=1, relief="solid")
        controls_card.grid(row=1, column=0, sticky="nsew")
        
        # Grid layout for control buttons
        for col_idx in range(6):
            controls_card.columnconfigure(col_idx, weight=1)
        controls_card.rowconfigure(0, weight=1)

        btn_style = {"bg": "#333333", "fg": THEME_TEXT, "activebackground": THEME_PRIMARY, "activeforeground": "#000000", "relief": "flat", "font": self.font_body, "pady": 8}
        
        self.btn_start = tk.Button(controls_card, text="▶ Start Webcam", command=self.on_start, **btn_style)
        self.btn_start.grid(row=0, column=0, padx=5, sticky="ew")

        self.btn_stop = tk.Button(controls_card, text="⏹ Stop Webcam", command=self.on_stop, state="disabled", **btn_style)
        self.btn_stop.grid(row=0, column=1, padx=5, sticky="ew")

        self.btn_pause = tk.Button(controls_card, text="⏸ Pause", command=self.on_pause, state="disabled", **btn_style)
        self.btn_pause.grid(row=0, column=2, padx=5, sticky="ew")

        self.btn_resume = tk.Button(controls_card, text="⏵ Resume", command=self.on_resume, state="disabled", **btn_style)
        self.btn_resume.grid(row=0, column=3, padx=5, sticky="ew")

        self.btn_screenshot = tk.Button(controls_card, text="📸 Screenshot", command=self.on_screenshot, state="disabled", **btn_style)
        self.btn_screenshot.grid(row=0, column=4, padx=5, sticky="ew")

        btn_exit = tk.Button(controls_card, text="❌ Exit App", command=self.on_exit, bg=THEME_ERROR, fg="#ffffff", activebackground="#ff3b30", relief="flat", font=self.font_body, pady=8)
        btn_exit.grid(row=0, column=5, padx=5, sticky="ew")

        # Right Column Sidebar Container
        right_frame = tk.Frame(self.root, bg=THEME_BACKGROUND, padx=15, pady=15)
        right_frame.grid(row=0, column=1, sticky="nsew")
        right_frame.columnconfigure(0, weight=1)
        
        # 5 distinct widgets stacked vertically
        for row_idx in range(5):
            right_frame.rowconfigure(row_idx, weight=1)

        # Card 1: Active Gesture Result Card
        self.gesture_card = tk.Frame(right_frame, bg=THEME_CARD_BG, padx=12, pady=10, bd=1, relief="solid")
        self.gesture_card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self.gesture_card.columnconfigure(0, weight=1)
        
        lbl_gest_title = tk.Label(self.gesture_card, text="DETECTED GESTURE", bg=THEME_CARD_BG, fg=THEME_TEXT_MUTED, font=self.font_body)
        lbl_gest_title.pack(anchor="w")
        self.lbl_gesture_val = tk.Label(self.gesture_card, text="No Webcam Feed", bg=THEME_CARD_BG, fg=THEME_PRIMARY, font=self.font_huge)
        self.lbl_gesture_val.pack(anchor="w", pady=(2, 0))
        self.lbl_hand_info = tk.Label(self.gesture_card, text="Handedness: - | Confidence: -", bg=THEME_CARD_BG, fg=THEME_TEXT, font=self.font_body)
        self.lbl_hand_info.pack(anchor="w", pady=(2, 0))

        # Card 2: Performance Statistics
        stats_card = tk.Frame(right_frame, bg=THEME_SURFACE, padx=12, pady=10, bd=1, relief="solid")
        stats_card.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        stats_card.columnconfigure(0, weight=1)
        stats_card.columnconfigure(1, weight=1)
        
        tk.Label(stats_card, text="PERFORMANCE METRICS", bg=THEME_SURFACE, fg=THEME_TEXT_MUTED, font=self.font_header).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
        
        self.lbl_fps = tk.Label(stats_card, text="FPS: -", bg=THEME_SURFACE, fg=THEME_TEXT, font=self.font_body)
        self.lbl_fps.grid(row=1, column=0, sticky="w")
        self.lbl_latency = tk.Label(stats_card, text="Latency: - ms", bg=THEME_SURFACE, fg=THEME_TEXT, font=self.font_body)
        self.lbl_latency.grid(row=1, column=1, sticky="w")
        self.lbl_cpu = tk.Label(stats_card, text="CPU: 0.0%", bg=THEME_SURFACE, fg=THEME_TEXT, font=self.font_body)
        self.lbl_cpu.grid(row=2, column=0, sticky="w")
        self.lbl_ram = tk.Label(stats_card, text="RAM: 0.0%", bg=THEME_SURFACE, fg=THEME_TEXT, font=self.font_body)
        self.lbl_ram.grid(row=2, column=1, sticky="w")

        # Card 3: Finger States & Joint Angles
        self.debug_card = tk.Frame(right_frame, bg=THEME_SURFACE, padx=12, pady=10, bd=1, relief="solid")
        self.debug_card.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        
        tk.Label(self.debug_card, text="FINGER STATES (DEBUG)", bg=THEME_SURFACE, fg=THEME_TEXT_MUTED, font=self.font_header).pack(anchor="w", pady=(0, 5))
        self.lbl_finger_states = tk.Label(self.debug_card, text="Thumb: -\nIndex: -\nMiddle: -\nRing: -\nPinky: -", bg=THEME_SURFACE, fg=THEME_SECONDARY, font=self.font_body, justify="left")
        self.lbl_finger_states.pack(anchor="w")

        # Card 4: Geometric Metrics
        geom_card = tk.Frame(right_frame, bg=THEME_SURFACE, padx=12, pady=10, bd=1, relief="solid")
        geom_card.grid(row=3, column=0, sticky="nsew", pady=(0, 10))
        geom_card.columnconfigure(0, weight=1)
        geom_card.columnconfigure(1, weight=1)
        
        tk.Label(geom_card, text="HAND GEOMETRY", bg=THEME_SURFACE, fg=THEME_TEXT_MUTED, font=self.font_header).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
        self.lbl_palm_width = tk.Label(geom_card, text="Palm Scale: -", bg=THEME_SURFACE, fg=THEME_TEXT, font=self.font_body)
        self.lbl_palm_width.grid(row=1, column=0, sticky="w")
        self.lbl_hand_rotation = tk.Label(geom_card, text="Rotation: - deg", bg=THEME_SURFACE, fg=THEME_TEXT, font=self.font_body)
        self.lbl_hand_rotation.grid(row=1, column=1, sticky="w")

        # Card 5: Settings / Dataset Recording Options
        opts_card = tk.Frame(right_frame, bg=THEME_SURFACE, padx=12, pady=10, bd=1, relief="solid")
        opts_card.grid(row=4, column=0, sticky="nsew")
        opts_card.columnconfigure(0, weight=1)
        opts_card.columnconfigure(1, weight=1)
        
        tk.Label(opts_card, text="RECORDER & OPTIONS", bg=THEME_SURFACE, fg=THEME_TEXT_MUTED, font=self.font_header).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))

        # Checkbox toggles
        self.var_explain = tk.BooleanVar(value=app_config.explain_mode)
        self.chk_explain = tk.Checkbutton(opts_card, text="Explain Mode (E)", variable=self.var_explain, command=self._on_explain_toggle, bg=THEME_SURFACE, fg=THEME_TEXT, selectcolor="#000000", font=self.font_body, activebackground=THEME_SURFACE)
        self.chk_explain.grid(row=1, column=0, sticky="w")

        self.var_debug = tk.BooleanVar(value=app_config.debug_mode)
        self.chk_debug = tk.Checkbutton(opts_card, text="Debug Overlay", variable=self.var_debug, command=self._on_debug_toggle, bg=THEME_SURFACE, fg=THEME_TEXT, selectcolor="#000000", font=self.font_body, activebackground=THEME_SURFACE)
        self.chk_debug.grid(row=1, column=1, sticky="w")

        # Dataset Label input
        tk.Label(opts_card, text="Label:", bg=THEME_SURFACE, fg=THEME_TEXT, font=self.font_body).grid(row=2, column=0, sticky="e", padx=(0, 5), pady=5)
        self.ent_dataset_label = tk.Entry(opts_card, bg="#333333", fg=THEME_TEXT, insertbackground=THEME_TEXT, relief="flat", font=self.font_body, width=12)
        self.ent_dataset_label.insert(0, app_config.active_dataset_label)
        self.ent_dataset_label.grid(row=2, column=1, sticky="w", pady=5)

        self.btn_record = tk.Button(
            opts_card, text="⏺ Record Dataset", command=self.on_toggle_recording,
            bg="#333333", fg=THEME_TEXT, relief="flat", font=self.font_body, activebackground=THEME_SECONDARY
        )
        self.btn_record.grid(row=3, column=0, columnspan=2, pady=5, sticky="ew")

    def _show_camera_off_screen(self) -> None:
        """Displays a placeholder image on the canvas representing the webcam is off."""
        # Create dark empty off-screen image
        off_image = Image.new("RGB", (self.frame_width, self.frame_height), color=(18, 18, 18))
        photo = ImageTk.PhotoImage(image=off_image)
        self.camera_canvas.configure(image=photo)
        self.camera_canvas.image = photo  # Keep reference

    def on_start(self) -> None:
        """Initializes and activates the camera reader stream thread."""
        try:
            self.camera_manager = CameraManager(
                device_index=app_config.camera.device_index,
                width=self.frame_width,
                height=self.frame_height
            )
            self.camera_manager.start()

            # Set GUI button states
            self.btn_start.configure(state="disabled")
            self.btn_stop.configure(state="normal")
            self.btn_pause.configure(state="normal")
            self.btn_resume.configure(state="disabled")
            self.btn_screenshot.configure(state="normal")
            self.lbl_gesture_val.configure(text="No Hand Detected", fg=THEME_SECONDARY)

            # Start video acquisition polling loop
            self.is_paused = False
            self.root.after(15, self._update_video_frame_loop)

        except Exception as error:
            messagebox.showerror("Camera Error", str(error))

    def on_stop(self) -> None:
        """Releases the camera hardware interface and stops polling."""
        if self.camera_manager:
            self.camera_manager.stop()
            self.camera_manager = None

        if app_config.record_dataset:
            self.on_toggle_recording()  # Stop recording if active

        # Re-set buttons
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.btn_pause.configure(state="disabled")
        self.btn_resume.configure(state="disabled")
        self.btn_screenshot.configure(state="disabled")

        self.lbl_gesture_val.configure(text="No Webcam Feed", fg=THEME_PRIMARY)
        self.lbl_hand_info.configure(text="Handedness: - | Confidence: -")
        self.lbl_finger_states.configure(text="Thumb: -\nIndex: -\nMiddle: -\nRing: -\nPinky: -")
        self.lbl_fps.configure(text="FPS: -")
        self.lbl_latency.configure(text="Latency: - ms")
        self.lbl_palm_width.configure(text="Palm Scale: -")
        self.lbl_hand_rotation.configure(text="Rotation: - deg")

        self._show_camera_off_screen()

    def on_pause(self) -> None:
        """Pauses frame updates without terminating the stream threads."""
        self.is_paused = True
        self.btn_pause.configure(state="disabled")
        self.btn_resume.configure(state="normal")
        self.lbl_gesture_val.configure(text="UI Paused", fg=THEME_ERROR)

    def on_resume(self) -> None:
        """Resumes display of processed camera frames."""
        self.is_paused = False
        self.btn_pause.configure(state="normal")
        self.btn_resume.configure(state="disabled")
        self.lbl_gesture_val.configure(text="Processing...", fg=THEME_SECONDARY)
        self.root.after(15, self._update_video_frame_loop)

    def on_screenshot(self) -> None:
        """Saves current processed video frame to screenshots folder."""
        if not self.camera_manager:
            return

        ret, frame = self.camera_manager.read()
        if not ret or frame is None:
            return

        # Perform detector inference to render overlays on screenshot
        hand_results = self.detector.detect(frame)
        for hand in hand_results:
            features = FeatureExtractor.extract(hand)
            classification = self.classifier.classify(features)
            DrawingEngine.draw_hand(
                frame, hand, classification,
                draw_bbox=self.var_debug.get(),
                draw_labels=True,
                draw_indices=self.var_debug.get()
            )

        # Create folder
        ss_dir = Path("screenshots")
        ss_dir.mkdir(exist_ok=True)
        filename = ss_dir / f"screenshot_{int(time.time())}.png"

        try:
            cv2.imwrite(str(filename), frame)
            messagebox.showinfo("Screenshot Saved", f"Successfully saved to:\n{filename}")
        except Exception as error:
            messagebox.showerror("Error", f"Failed to save screenshot: {error}")

    def on_toggle_recording(self) -> None:
        """Starts/Stops landmark dataset recording to disk."""
        if not app_config.record_dataset:
            # Start Recording
            label = self.ent_dataset_label.get().strip()
            if not label:
                messagebox.showwarning("Validation Error", "Please provide a valid gesture class label (e.g. 'fist', 'peace').")
                return
            
            app_config.active_dataset_label = label
            app_config.record_dataset = True
            self.ent_dataset_label.configure(state="disabled")
            self.btn_record.configure(text="🔴 STOP RECORDING", bg=THEME_ERROR, fg="#ffffff")
        else:
            # Stop Recording
            app_config.record_dataset = False
            self.ent_dataset_label.configure(state="normal")
            self.btn_record.configure(text="⏺ Record Dataset", bg="#333333", fg=THEME_TEXT)

    def _on_explain_toggle(self) -> None:
        """Synchronizes GUI checkbox with app configuration state."""
        app_config.explain_mode = self.var_explain.get()

    def _on_debug_toggle(self) -> None:
        """Synchronizes GUI checkbox with app configuration state."""
        app_config.debug_mode = self.var_debug.get()

    def _on_explain_key(self, event: tk.Event) -> None:
        """Triggers a terminal print break when the user presses 'E' key."""
        if not self.camera_manager or not self.camera_manager.is_running:
            return
            
        ret, frame = self.camera_manager.read()
        if not ret or frame is None:
            return
            
        hand_results = self.detector.detect(frame)
        if not hand_results:
            print("\n[EXPLAIN MODE] No hands detected in frame.")
            return

        for idx, hand in enumerate(hand_results):
            features = FeatureExtractor.extract(hand)
            classification = self.classifier.classify(features)
            self._print_verbose_explanation(idx, hand, features, classification)

    def _print_verbose_explanation(
        self, index: int, hand: HandResult, features: HandFeatures, classification: ClassificationResult
    ) -> None:
        """Formats and prints detailed logical rules evaluated by the classifier to terminal."""
        print("\n" + "=" * 50)
        print(f"EXPLAIN MODE GESTURE AUDIT (Hand Index: {index})")
        print(f"Handedness: {features.handedness} (MediaPipe Conf: {hand.confidence * 100:.1f}%)")
        print(f"Scale/Palm Size: {features.palm_size:.4f}")
        print(f"Hand Rotation: {features.hand_rotation:.1f} degrees")
        print(f"Classification Decision: '{classification.name}' ({classification.confidence:.0f}%)")
        print("-" * 50)
        
        print("FINGER STATES:")
        for name in ["thumb", "index", "middle", "ring", "pinky"]:
            state = features.finger_states[name]
            angle = features.finger_angles[name]
            print(f"  - {name.capitalize()}: {state:<6} (Joint Angle: {angle:.1f}°)")
        
        print("\nRULE ENGINE AUDIT:")
        if classification.name != "Unknown":
            print(f"Result: SUCCESS. Matched {len(classification.matched_rules)}/{classification.total_rules} rules.")
            for rule in classification.matched_rules:
                print(f"  [✓] {rule}")
        else:
            print("Result: FAILED to match any gesture definition.")
            print("Failed constraints catalog:")
            for rule in classification.failed_rules:
                print(f"  [✗] {rule}")
        print("=" * 50 + "\n")

    def _update_video_frame_loop(self) -> None:
        """Continuously pulls frames, performs MediaPipe + Rules inference, overlays, and renders to GUI canvas."""
        if self.is_paused or self.camera_manager is None or not self.camera_manager.is_running:
            return

        ret, frame = self.camera_manager.read()
        if ret and frame is not None:
            # Record start time for inference latency tracking
            inf_start = time.time()
            
            # Detect Hands
            hand_results = self.detector.detect(frame)
            
            # Reset UI cards if no hand detected
            if not hand_results:
                self.lbl_gesture_val.configure(text="No Hand Detected", fg=THEME_SECONDARY)
                self.lbl_hand_info.configure(text="Handedness: - | Confidence: -")
                self.lbl_finger_states.configure(text="Thumb: -\nIndex: -\nMiddle: -\nRing: -\nPinky: -")
                self.lbl_palm_width.configure(text="Palm Scale: -")
                self.lbl_hand_rotation.configure(text="Rotation: - deg")
            
            for idx, hand in enumerate(hand_results):
                # 1. Feature Extraction
                features = FeatureExtractor.extract(hand)
                
                # 2. Rule Classification
                classification = self.classifier.classify(features)
                
                # 3. Dynamic UI Updates (Primary Hand idx 0)
                if idx == 0:
                    self._update_right_panel_data(hand, features, classification)
                    
                    # Log Explanation to terminal if Auto-Explain mode checkbox is checked
                    if app_config.explain_mode:
                        self._print_verbose_explanation(idx, hand, features, classification)
                        
                    # Save sample to dataset if Record mode is active
                    if app_config.record_dataset:
                        try:
                            save_dataset_sample(
                                label=app_config.active_dataset_label,
                                raw_landmarks=features.raw_landmarks,
                                finger_states=features.finger_states,
                                confidence=classification.confidence,
                                handedness=features.handedness,
                                resolution=(self.frame_width, self.frame_height),
                                dataset_dir=app_config.paths.dataset_dir
                            )
                        except Exception as error:
                            logger.error(f"Failed to record dataset sample: {error}")

                # 4. Draw Skeleton/Landmark annotations on OpenCV frame
                DrawingEngine.draw_hand(
                    frame, hand, classification,
                    draw_bbox=self.var_debug.get(),
                    draw_labels=True,
                    draw_indices=self.var_debug.get()
                )

            # End latency timing
            self.last_inference_time_ms = (time.time() - inf_start) * 1000
            
            # Render Top status bar (FPS + Latency)
            DrawingEngine.draw_status_bar(
                frame,
                fps=self.camera_manager.fps,
                inference_time_ms=self.last_inference_time_ms,
                explain_active=app_config.explain_mode,
                debug_active=app_config.debug_mode
            )

            # Convert OpenCV frame (BGR) to Tkinter-compatible PhotoImage
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb_frame)
            photo = ImageTk.PhotoImage(image=pil_image)
            
            # Render to canvas label
            self.camera_canvas.configure(image=photo)
            self.camera_canvas.image = photo

        # Enforce next polling frame callback
        self.root.after(15, self._update_video_frame_loop)

    def _update_right_panel_data(self, hand: HandResult, features: HandFeatures, classification: ClassificationResult) -> None:
        """Updates text values in side cards with primary hand metrics.

        Args:
            hand: Core HandResult.
            features: Computed HandFeatures.
            classification: Core ClassificationResult.
        """
        # Card 1: Gesture Result
        text_color = THEME_PRIMARY if classification.name != "Unknown" else THEME_ERROR
        self.lbl_gesture_val.configure(text=classification.name, fg=text_color)
        
        hand_info = f"Handedness: {features.handedness} ({hand.confidence*100:.0f}%) | Rules Match: {classification.confidence:.0f}%"
        self.lbl_hand_info.configure(text=hand_info)

        # Card 3: Finger States
        finger_text = (
            f"Thumb:  {features.finger_states['thumb']:<6} ({features.finger_angles['thumb']:.1f}°)\n"
            f"Index:  {features.finger_states['index']:<6} ({features.finger_angles['index']:.1f}°)\n"
            f"Middle: {features.finger_states['middle']:<6} ({features.finger_angles['middle']:.1f}°)\n"
            f"Ring:   {features.finger_states['ring']:<6} ({features.finger_angles['ring']:.1f}°)\n"
            f"Pinky:  {features.finger_states['pinky']:<6} ({features.finger_angles['pinky']:.1f}°)"
        )
        self.lbl_finger_states.configure(text=finger_text)

        # Card 4: Hand Geometry
        self.lbl_palm_width.configure(text=f"Palm Scale: {features.palm_size:.4f}")
        self.lbl_hand_rotation.configure(text=f"Rotation: {features.hand_rotation:.1f} deg")

    def _update_system_stats_loop(self) -> None:
        """Background routine updating system performance metrics at longer intervals."""
        if self.camera_manager and self.camera_manager.is_running:
            self.lbl_fps.configure(text=f"FPS: {self.camera_manager.fps:.1f}")
            self.lbl_latency.configure(text=f"Latency: {self.last_inference_time_ms:.1f} ms")

            # Query system CPU/RAM usage
            cpu, ram = get_system_metrics()
            self.lbl_cpu.configure(text=f"CPU: {cpu:.1f}%")
            self.lbl_ram.configure(text=f"RAM: {ram:.1f}%")

        # Repeat query in 1500ms
        self.root.after(1500, self._update_system_stats_loop)

    def on_exit(self) -> None:
        """Safely releases pipeline handles and closes GUI frame handles."""
        logger.info("Application shutting down...")
        self.on_stop()
        self.detector.close()
        self.root.destroy()
        logger.info("Application shut down cleanly.")
