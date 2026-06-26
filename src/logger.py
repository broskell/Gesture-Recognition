"""Logging configuration module for HandGesture Studio.

Sets up a unified, thread-safe logger writing to the console and a local rolling log file.
"""

import logging
import os
from pathlib import Path


def setup_logger(name: str = "HandGestureStudio") -> logging.Logger:
    """Configures and returns the application logger.

    Creates a log file at logs/gesture.log with a standard format including
    timestamp, log level, and message.

    Args:
        name: Name of the logger instance.

    Returns:
        logging.Logger: The configured logger instance.
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if logger is already configured
    if logger.handlers:
        return logger
        
    logger.setLevel(logging.DEBUG)

    # Create logs directory if not exists
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "gesture.log"

    # Common formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File Handler
    try:
        file_handler = logging.FileHandler(filename=log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except IOError as error:
        # Fallback if logs directory/file is unwritable
        print(f"Warning: Could not create log file at {log_file} due to: {error}")

    return logger


# Global application logger
logger = setup_logger()
