"""Application entry point for HandGesture Studio.

Sets up logging, configures the root Tkinter application lifecycle, and handles
OS and Keyboard interrupts gracefully.
"""

import sys
import tkinter as tk
from src.logger import logger
from src.gui import HandGestureStudioApp


def main() -> None:
    """Initializes and runs the HandGesture Studio desktop application."""
    logger.info("Starting HandGesture Studio application...")
    
    try:
        root = tk.Tk()
        
        # Instantiate App
        app = HandGestureStudioApp(root)
        
        # Start Main loop
        logger.info("Entering Tkinter GUI mainloop.")
        root.mainloop()
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user via terminal (KeyboardInterrupt). Shutting down...")
        sys.exit(0)
    except Exception as error:
        logger.critical(f"Unhandled exception during startup or mainloop: {error}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
