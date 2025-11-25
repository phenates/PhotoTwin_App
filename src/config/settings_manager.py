#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Settings management for PhotoTwin Application

This module handles loading, validating and saving settings to persist 
between application sessions.
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional

from src.config.constants import (DEFAULT_HASH_SIZE, DEFAULT_THEME,
                                  DEFAULT_THRESHOLD)
from src.utils.app_notifier import notifier
from src.utils.exceptions import ConfigurationError


@dataclass
class SettingsManager:
    """
    App settings that persist between sessions.

    Default values are imported from constants.py to ensure consistency.

    Attributes:
        threshold (float): Similarity threshold percentage (0-100)
        hash_size (int): Hash size for image comparison (1-32)
        last_folder (str): Last selected folder path
        window_size (tuple): Window size as (width, height) tuple
        window_position (tuple): Window position as (x, y) tuple, or None for system default
        theme (str): UI theme name
        font_size (int): Base font size for UI elements (8-16, default: 10)
    """
    threshold: float = DEFAULT_THRESHOLD
    hash_size: int = DEFAULT_HASH_SIZE
    last_folder: str = ""
    window_size: tuple = (1200, 800)
    window_position: Optional[tuple] = None
    theme: str = DEFAULT_THEME
    font_size: int = 10

    @classmethod
    def _get_settings_file_path(cls) -> Path:
        """
        Get the path to the settings file.

        Returns:
            Path: Path to settings.json in user's home directory
        """
        # Use user's home directory for cross-platform compatibility
        settings_dir = Path.home() / ".phototwin"
        settings_file = settings_dir / "settings.json"
        return settings_file

    @classmethod
    def load(cls) -> "SettingsManager":
        """
        Load settings from file.

        If the settings file doesn't exist or is invalid, returns
        default settings.

        Returns:
            SettingsManager: Loaded or default settings
        """
        settings_file = cls._get_settings_file_path()

        if not settings_file.exists():
            notifier.info("No settings file found, using defaults values")
            return cls()

        try:
            with open(settings_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Validate theme - ensure it's a valid ttkbootstrap theme
            valid_themes = [
                'darkly', 'cyborg', 'superhero', 'solar',  # Dark themes
                'flatly', 'litera', 'minty', 'pulse', 'sandstone', 'yeti'  # Light themes
            ]
            if 'theme' in data and data['theme'] not in valid_themes:
                notifier.warning(
                    f"Invalid theme '{data['theme']}', using default 'darkly'")
                data['theme'] = 'darkly'

            notifier.info(f"Settings loaded from {settings_file}")
            return cls(**data)

        except json.JSONDecodeError:
            notifier.warning("Invalid settings file format, using defaults")
            return cls()
        except TypeError:
            notifier.warning("Incompatible settings format, using defaults")
            return cls()
        except Exception as e:
            notifier.error("Error loading settings", exception=e)
            return cls()

    def save(self) -> bool:
        """
        Save settings to file.

        Creates the settings directory if it doesn't exist.

        Returns:
            bool: True if save successful, False otherwise
        """
        settings_file = self._get_settings_file_path()

        try:
            # Create directory if it doesn't exist
            settings_file.parent.mkdir(parents=True, exist_ok=True)

            # Save settings
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self), f, indent=2)

            notifier.info("Settings saved successfully")
            return True

        except PermissionError as e:
            notifier.error("Permission denied saving settings", exception=e)
            return False
        except Exception as e:
            notifier.error("Error saving settings", exception=e)
            return False

    def validate(self) -> bool:
        """
        Validate preference values are within acceptable ranges.

        Returns:
            bool: True if all values are valid

        Raises:
            ConfigurationError: If any value is invalid
        """
        # Validate threshold
        if not 0 <= self.threshold <= 100:
            raise ConfigurationError(
                f"Threshold must be between 0 and 100, got {self.threshold}"
            )

        # Validate hash_size
        if not 1 <= self.hash_size <= 32:
            raise ConfigurationError(
                f"Hash size must be between 1 and 32, got {self.hash_size}"
            )

        # Validate font_size
        if not 8 <= self.font_size <= 16:
            notifier.warning(
                f"Font size must be between 8 and 16, resetting to 10")
            self.font_size = 10

        # Validate last_folder exists (if specified)
        if self.last_folder and not Path(self.last_folder).exists():
            notifier.warning(
                f"Last folder no longer exists: {self.last_folder}")
            self.last_folder = ""  # Reset to empty

        return True

    def reset_to_defaults(self):
        """Reset all settings to default values."""
        defaults = SettingsManager()
        self.threshold = defaults.threshold
        self.hash_size = defaults.hash_size
        self.last_folder = defaults.last_folder
        self.window_size = defaults.window_size
        self.window_position = defaults.window_position
        self.theme = defaults.theme
        self.font_size = defaults.font_size
        notifier.info("Reset settings to defaults")
