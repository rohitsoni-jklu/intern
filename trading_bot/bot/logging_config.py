import logging
from pathlib import Path
from typing import Optional


LOG_FILE_NAME = "trading_bot.log"


def _get_log_file_path() -> Path:
    """
    Resolve the absolute path to the log file.

    Returns:
        Path: Path to the log file in the project-level logs directory.
    """
    # This file lives in trading_bot/bot/logging_config.py
    # logs directory is trading_bot/logs
    current_file = Path(__file__).resolve()
    project_root = current_file.parents[1]
    logs_dir = project_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir / LOG_FILE_NAME


def setup_logging(level: int = logging.INFO, log_file: Optional[Path] = None) -> None:
    """
    Configure root logger for the trading bot.

    Logging goes both to console (stderr) and to logs/trading_bot.log.

    Args:
        level: Logging level, defaults to logging.INFO.
        log_file: Optional custom log file path, mainly for tests.
    """
    logger = logging.getLogger()

    # Avoid configuring logging multiple times if setup_logging is called repeatedly.
    if getattr(logger, "_trading_bot_configured", False):
        return

    logger.setLevel(level)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    log_path = log_file or _get_log_file_path()
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger._trading_bot_configured = True  # type: ignore[attr-defined]

