
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def configure_logging(log_directory: str | Path) -> logging.Logger:
    """
    Configure application logging with automatic log rotation.

    Logs are written to application.log.
    Old logs are retained as backup files.
    """

    log_directory = Path(log_directory)
    log_directory.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("file_management_agent")
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers if configuration is called again.
    if logger.handlers:
        return logger

    log_file = log_directory / "application.log"

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
