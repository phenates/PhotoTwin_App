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
DEFAULT_THEME = "radiance"

# Temp folder configuration
TEMP_FOLDER_BASE = '.phototwin'
TEMP_SUBFOLDER = 'temp'
