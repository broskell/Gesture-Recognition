"""Camera management module for HandGesture Studio.

Provides a thread-safe CameraManager to capture frames from webcams in a background
thread to prevent UI latency.
"""

import cv2
import threading
import time
from typing import Optional, Tuple, List
from src.logger import logger
from src.exceptions import CameraException


class CameraManager:
    """Manages OpenCV webcam capture in a thread-safe background process."""

    def __init__(self, device_index: int = 0, width: int = 640, height: int = 480) -> None:
        """Initializes the CameraManager settings.

        Args:
            device_index: OpenCV webcam index.
            width: Target frame width.
            height: Target frame height.
        """
        self.device_index: int = device_index
        self.width: int = width
        self.height: int = height
        
        self._cap: Optional[cv2.VideoCapture] = None
        self._running: bool = False
        self._frame: Optional[cv2.Mat] = None
        self._lock: threading.Lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        
        # FPS calculation variables
        self._fps: float = 0.0
        self._frame_count: int = 0
        self._start_time: float = time.time()
        self._frame_time: float = 0.0

    def start(self) -> None:
        """Starts the webcam capture thread.

        Raises:
            CameraException: If the camera cannot be opened.
        """
        if self._running:
            logger.warning("Camera is already running.")
            return

        logger.info(f"Opening webcam device index {self.device_index}...")
        self._cap = cv2.VideoCapture(self.device_index)
        
        if not self._cap.isOpened():
            logger.error(f"Failed to open webcam index {self.device_index}.")
            raise CameraException(
                f"Webcam (index {self.device_index}) could not be opened. "
                "Ensure it is connected, not in use by another application, "
                "and permissions are granted."
            )

        # Set resolution
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
        # Retrieve actual resolution set by driver
        actual_w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        logger.info(f"Webcam opened successfully. Resolution: {actual_w}x{actual_h}")

        self._running = True
        self._start_time = time.time()
        self._frame_count = 0
        self._thread = threading.Thread(target=self._update_loop, name="CameraThread", daemon=True)
        self._thread.start()

    def _update_loop(self) -> None:
        """Continuously reads frames from the camera in a background thread."""
        while self._running:
            if self._cap is None:
                break
            
            loop_start = time.time()
            ret, frame = self._cap.read()
            
            if not ret:
                logger.error("Failed to read frame from webcam.")
                # Brief sleep to prevent resource thrashing on error
                time.sleep(0.01)
                continue
            
            # Update frame thread-safely
            with self._lock:
                self._frame = frame.copy()
            
            # Calculate FPS and latency metrics
            self._frame_count += 1
            self._frame_time = time.time() - loop_start
            
            elapsed = time.time() - self._start_time
            if elapsed >= 1.0:
                self._fps = self._frame_count / elapsed
                self._frame_count = 0
                self._start_time = time.time()

    def read(self) -> Tuple[bool, Optional[cv2.Mat]]:
        """Returns the latest frame captured thread-safely.

        Returns:
            Tuple[bool, Optional[cv2.Mat]]: Success flag and the frame image matrix.
        """
        with self._lock:
            if self._frame is None:
                return False, None
            return True, self._frame.copy()

    def stop(self) -> None:
        """Stops the camera thread and releases webcam hardware resources."""
        logger.info("Stopping camera thread and releasing hardware resources...")
        self._running = False
        
        if self._thread is not None:
            self._thread.join(timeout=1.0)
            
        with self._lock:
            if self._cap is not None:
                self._cap.release()
                self._cap = None
            self._frame = None
            
        logger.info("Camera released successfully.")

    @property
    def is_running(self) -> bool:
        """Returns whether the capture thread is active."""
        return self._running

    @property
    def fps(self) -> float:
        """Returns the current camera acquisition frame rate."""
        return self._fps

    @property
    def frame_time(self) -> float:
        """Returns the processing time for the latest frame (seconds)."""
        return self._frame_time

    @staticmethod
    def list_available_cameras(max_to_test: int = 5) -> List[int]:
        """Scans system indexes to identify available webcam devices.

        Args:
            max_to_test: Limit of camera indices to probe.

        Returns:
            List[int]: List of available camera device indices.
        """
        available = []
        for index in range(max_to_test):
            cap = cv2.VideoCapture(index)
            if cap.isOpened():
                available.append(index)
                cap.release()
        return available
