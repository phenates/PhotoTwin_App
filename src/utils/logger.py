#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Logging configuration for PhotoTwin Application

This module provides a centralized logging setup with rotating file handlers.
"""

import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path


def setup_logger(
    name='phototwin',
    # level=logging.INFO,
    level=logging.DEBUG,
    log_file='phototwin.log',
    max_bytes=10*1024*1024,  # 10MB
    backup_count=3
):
    """
    Setup application logger with console and rotating file handlers.

    Args:
        name (str): Logger name
        level (int): Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file (str): Log file path
        max_bytes (int): Maximum size of log file before rotation (default: 10MB)
        backup_count (int): Number of backup files to keep (default: 3)

    Returns:
        logging.Logger: Configured logger instance
    """
    logger = logging.getLogger(name)

    # Avoid duplicate handlers if logger already exists
    if logger.handlers:
        return logger

    logger.setLevel(level)

    # Console handler - INFO and above
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)

    # File handler - DEBUG and above (rotating)
    # Ensure log directory exists
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    file_handler.setFormatter(file_formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


# Create default logger instance
logger = setup_logger()
