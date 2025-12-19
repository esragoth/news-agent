"""
Core logging functionality.

This module contains the core implementation of the logging system.
"""

import datetime
import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional

try:
    from colorama import Fore, Style, init

    # Initialize colorama for cross-platform color support
    init(autoreset=True)
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False
    # Fallback colors (ANSI codes) if colorama is not available
    class Fore:
        BLACK = "\033[30m"
        RED = "\033[31m"
        GREEN = "\033[32m"
        YELLOW = "\033[33m"
        BLUE = "\033[34m"
        MAGENTA = "\033[35m"
        CYAN = "\033[36m"
        WHITE = "\033[37m"
        RESET = "\033[0m"
        LIGHTBLUE_EX = "\033[94m"
        LIGHTCYAN_EX = "\033[96m"

    class Style:
        RESET_ALL = "\033[0m"
        BRIGHT = "\033[1m"
        DIM = "\033[2m"


class ColoredFormatter(logging.Formatter):
    """Custom formatter that adds colors to console output."""

    # Color mapping for different log levels
    COLORS = {
        "DEBUG": Fore.LIGHTBLUE_EX if COLORAMA_AVAILABLE else "\033[94m",
        "INFO": Fore.GREEN,
        "WARNING": Fore.YELLOW,
        "ERROR": Fore.RED,
        "CRITICAL": Fore.MAGENTA,
    }

    def __init__(self, use_colors: bool = True, *args, **kwargs):
        # Don't pass format to parent, we'll handle it ourselves
        super().__init__(*args, **kwargs)
        self.use_colors = use_colors and COLORAMA_AVAILABLE

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record with colors if enabled."""
        # Format: [dd/mm HH:mm:ss | module | L]: message
        # Get first letter of level
        level_char = record.levelname[0]

        # Format date as dd/mm HH:mm:ss
        dt = datetime.datetime.fromtimestamp(record.created)
        date_str = dt.strftime("%d/%m %H:%M:%S")

        # Get module name (logger name)
        module = record.name

        # Format the message
        log_message = f"[{module}|{level_char}]: {record.getMessage()}"

        if self.use_colors:
            # Get the color for this log level
            color = self.COLORS.get(record.levelname, "")
            # Apply color to the entire message
            log_message = f"{color}{log_message}{Style.RESET_ALL}"

        return log_message


class FileFormatter(logging.Formatter):
    """Plain formatter for file output (no colors)."""

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record without colors."""
        # Format: [dd/mm HH:mm:ss | module | L]: message
        # Get first letter of level
        level_char = record.levelname[0]

        # Format date as dd/mm HH:mm:ss
        dt = datetime.datetime.fromtimestamp(record.created)
        date_str = dt.strftime("%d/%m %H:%M:%S")

        # Get module name (logger name)
        module = record.name

        # Format the message
        log_message = f"[{date_str} | {module} | {level_char}]: {record.getMessage()}"

        return log_message


def setup_logger(
    name: str = "data-inference",
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    log_dir: Optional[str] = None,
    console_format: Optional[str] = None,
    file_format: Optional[str] = None,
    use_colors: bool = True,
) -> logging.Logger:
    """
    Set up a logger with both file and console handlers.

    Args:
        name: Logger name (default: "data-inference")
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Name of the log file (default: log.log)
        log_dir: Directory to store log files (default: ./log)
        console_format: Format string for console output (unused, kept for compatibility)
        file_format: Format string for file output (unused, kept for compatibility)
        use_colors: Whether to use colors in console output

    Returns:
        Configured logger instance
    """
    # Get or create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Prevent duplicate handlers if logger is already configured
    if logger.handlers:
        return logger

    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    console_formatter = ColoredFormatter(use_colors=use_colors)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler with rotation (no colors)
    # Determine log file path
    if log_dir:
        log_dir_path = Path(log_dir)
        log_dir_path.mkdir(parents=True, exist_ok=True)
    else:
        log_dir_path = Path("./log")
        log_dir_path.mkdir(parents=True, exist_ok=True)

    if log_file:
        log_file_path = log_dir_path / log_file
    else:
        log_file_path = log_dir_path / "log.log"

    # Use RotatingFileHandler with 10MB max size
    max_bytes = 10 * 1024 * 1024  # 10MB
    # Set to a very high number to keep all rotated files indefinitely
    backup_count = 999999
    file_handler = logging.handlers.RotatingFileHandler(
        log_file_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    file_formatter = FileFormatter()
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance. If no logger is configured, sets up a default one.

    Args:
        name: Logger name (default: "data-inference")

    Returns:
        Logger instance
    """
    if name is None:
        name = "data-inference"

    logger = logging.getLogger(name)

    # If logger has no handlers, check if any parent logger has handlers
    # If a parent has handlers, don't add handlers to this logger (let it propagate)
    # This prevents duplicate log messages
    if not logger.handlers:
        # Check if any parent logger in the hierarchy has handlers
        parent_has_handlers = False
        parent_name = name
        while parent_name:
            # Move up to parent logger name first (before checking)
            if '.' in parent_name:
                parent_name = '.'.join(parent_name.split('.')[:-1])
            else:
                break
            
            # Check if this parent logger has handlers
            parent_logger = logging.getLogger(parent_name)
            if parent_logger.handlers:
                parent_has_handlers = True
                break
        
        # Only set up handlers if no parent has handlers
        if not parent_has_handlers:
            setup_logger(name=name)

    return logger

