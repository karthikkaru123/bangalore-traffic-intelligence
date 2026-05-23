"""Structured logging setup for all services."""

import logging
import sys


def setup_logging(level: str = "INFO", service_name: str = "btip") -> logging.Logger:
    """Configure root logger with a consistent format."""
    log_level = getattr(logging, level.upper(), logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(log_level)

    logger = logging.getLogger(service_name)
    logger.setLevel(log_level)
    return logger
