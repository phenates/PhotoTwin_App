#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Constants and configuration values for PhotoTwin Application
"""

from src.version import format_version

# Application metadata
VERSION = format_version()  # Imported from version.py
APP_NAME = "PhotoTwin"
AUTHOR = "phenates"

# Default settings
DEFAULT_THRESHOLD = 95.0  # Similarity threshold percentage
DEFAULT_HASH_SIZE = 8  # Hash resolution size
DEFAULT_DISPLAY_RESIZE_DIM = 550  # Display resize dimension (currently unused)

# Supported image formats
SUPPORTED_IMAGE_FORMATS = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')

# Archive folder name
ARCHIVE_FOLDER_NAME = 'archive_PhotoTwin'

# Welcome message
WELCOME_TEXT = """
    !!! Welcome to the PhotoTwin application !!!
    PhotoTwin is designed to help you identify and manage duplicate or highly similar images, and move them to a dedicated archive folder.

    !!! Please use Help button before using this app... !!!
"""

# Help text (placeholder)
HELP_TEXT = """ Help Text """

# Required libraries
REQUIRED_LIBRARIES = {
    "PIL": "Pillow",
    "tkinter": "tk",
    "imagehash": "ImageHash",
    "subprocess": "subprocess",
    "multiprocessing": "multiprocessing",
    "os": "os",
    "sys": "sys",
    "shutil": "shutil",
    "importlib": "importlib"
}

# EXIF date tags (in order of preference)
EXIF_DATE_TAGS = [
    'EXIF DateTimeOriginal',
    'EXIF DateTimeDigitized',
    'Image DateTime',
    'EXIF DateTime'
]

# PIL EXIF date keys
PIL_EXIF_DATE_KEYS = [
    'DateTimeOriginal',
    'DateTimeDigitized',
    'DateTime'
]

# UI Theme
DEFAULT_THEME = "darkly"

# Temp folder configuration
TEMP_FOLDER_BASE = '.phototwin'
TEMP_SUBFOLDER = 'temp'

# ═══════════════════════════════════════════════════════════
# LOGGING CONFIGURATION
# ═══════════════════════════════════════════════════════════

import logging

# Log levels (standard Python logging levels)
LOG_LEVEL_DEBUG = logging.DEBUG      # 10 - Detailed debug information
LOG_LEVEL_INFO = logging.INFO        # 20 - General informational messages
LOG_LEVEL_WARNING = logging.WARNING  # 30 - Warning messages
LOG_LEVEL_ERROR = logging.ERROR      # 40 - Error messages
LOG_LEVEL_CRITICAL = logging.CRITICAL # 50 - Critical errors

# Default log level for the application
# Change this to control overall logging verbosity:
# - DEBUG: Show everything (very verbose, for development)
# - INFO: Show general operations (recommended for production)
# - WARNING: Show only warnings and errors
# - ERROR: Show only errors
DEFAULT_LOG_LEVEL = LOG_LEVEL_INFO

# File logging configuration
LOG_FILE_ENABLED = True              # Enable/disable file logging
LOG_FILE_MAX_BYTES = 10 * 1024 * 1024  # 10 MB per log file
LOG_FILE_BACKUP_COUNT = 3            # Keep 3 backup log files

# UI logging configuration
UI_LOG_ENABLED = True                # Show logs in UI text widget
UI_LOG_MIN_LEVEL = LOG_LEVEL_INFO    # Minimum level to show in UI (INFO and above)

# Dialog notifications configuration
DIALOG_AUTO_SHOW_WARNING = False     # Auto-show dialog for warnings (can be intrusive)
DIALOG_AUTO_SHOW_ERROR = False       # Auto-show dialog for errors (use toast instead)
DIALOG_AUTO_SHOW_CRITICAL = True     # Auto-show dialog for critical errors (blocking)

# Toast notification configuration (non-blocking notifications)
TOAST_ENABLED = True                 # Enable toast notifications for errors/warnings
TOAST_DURATION_MS = 3000             # Toast display duration in milliseconds
TOAST_POSITION = 'bottom-right'      # Position: 'top-left', 'top-right', 'bottom-left', 'bottom-right'
