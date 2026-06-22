"""Application logger configuration."""

import logging
import sys
from pythonjsonlogger import jsonlogger
from app.config import settings


def setup_logger() -> logging.Logger:
    """Set up and return the application logger."""
    logger = logging.getLogger("hermes_gateway")
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    handler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )
    handler.setFormatter(formatter)
    logger.handlers.clear()
    logger.addHandler(handler)

    return logger


logger = setup_logger()
