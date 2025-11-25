#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Version management for PhotoTwin Application

This module contains the version information following Semantic Versioning (SemVer).
Format: MAJOR.MINOR.PATCH

- MAJOR: Incompatible changes, major refactor
- MINOR: New features, backwards compatible
- PATCH: Bug fixes, small improvements
"""

__version__ = "1.13.0"
__version_info__ = (1, 13, 0)

# Version history
VERSION_HISTORY = {
    "1.0.0": "Initial release - Monolithic architecture",
    "1.1.0": "Refactor: Modularize code into MVC architecture",
    "1.2.0": "Refactor: Decompose complex functions into smaller methods",
    "1.2.1": "perf: 3.25x faster hash calculation with ThreadPoolExecutor",
    "1.2.2": "fix: Skip and Stop buttons workflow issues",
    "1.3.0": "refactor: Reorganize project structure for better maintainability",
    "1.4.0": "feat: Add robust error handling with custom exceptions and logging",
    "1.4.1": "Test: bump version script",
    "1.5.0": "feat: Add user preferences persistence with automatic save/restore",
    "1.5.1": "test: bump script test",
    "1.5.2": "feat: Add image metadata viewer with EXIF display",
    "1.6.0": "feat: UI ttkBootstrap migration",
    "1.7.0": "feat: add two phases (compare/review) for Similarity function",
    "1.8.0": "refactor: Extract similarity workflow to SimilarityProcessController",
    "1.9.0": "feat: Architecture refactoring + K-d Tree optimization implementation",
    "1.10.0": "feat: New UI design & refactor UI architecture",
    "1.11.0": "feat: add Previous comparaison with restore & rotation images functionality to review mode ",
    "1.12.0": "feat: add recursive fonctionality from selected folder (root folder)",
    "1.13.0": "perf: add LRU cache for image hash calculation",
}


def get_version():
    """
    Get the current version string.

    Returns:
        str: Current version (e.g., "1.2.0")
    """
    return __version__


def get_version_info():
    """
    Get the current version as a tuple.

    Returns:
        tuple: Version tuple (major, minor, patch)
    """
    return __version_info__


def get_version_history():
    """
    Get the version history.

    Returns:
        dict: Dictionary mapping versions to their descriptions
    """
    return VERSION_HISTORY


def format_version(prefix="v"):
    """
    Format version with optional prefix.

    Args:
        prefix (str): Prefix to add before version (default: "v")

    Returns:
        str: Formatted version (e.g., "v1.2.0")
    """
    return f"{prefix}{__version__}"
