"""
logger.py
----------
Provides a centralized logger for the LLM Gateway.
Formats logs consistently and adjusts verbosity based on environment.
"""

import logging
import os

def get_logger(name: str):
    """
    Returns a configured logger instance with a consistent format.
    Automatically adapts to ENV: 'dev', 'prod', or 'test'.
    """
    logger = logging.getLogger(name)

    # Avoid duplicate handlers in case of multiple imports
    if not logger.handlers:
        log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(log_level)

    return logger
