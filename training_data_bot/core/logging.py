import logging
from contextlib import contextmanager

def get_logger(name: str) -> logging.Logger:
    """Creates a formatted logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

@contextmanager
def LogContext(operation: str, **kwargs):
    """Context manager for logging operations."""
    logger = get_logger("training_data_bot.context")
    logger.debug(f"Starting {operation}: {kwargs}")
    try:
        yield
    finally:
        logger.debug(f"Finished {operation}")