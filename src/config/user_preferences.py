#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
User preferences management for PhotoTwin Application

This module handles loading and saving user preferences to persist settings
between application sessions.
"""

import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional
from src.config.constants import DEFAULT_THRESHOLD, DEFAULT_HASH_SIZE, DEFAULT_THEME
from src.utils.exceptions import ConfigurationError
from src.utils.app_notifier import notifier


@dataclass
class UserPreferences:
    """
    User preferences that persist between sessions.

    Default values are imported from constants.py to ensure consistency.

    Attributes:
        threshold (float): Similarity threshold percentage (0-100)
        hash_size (int): Hash size for image comparison (1-32)
        last_folder (str): Last selected folder path
        window_size (tuple): Window size as (width, height) tuple
        window_position (tuple): Window position as (x, y) tuple, or None for system default
        theme (str): UI theme name
    """
    threshold: float = DEFAULT_THRESHOLD
    hash_size: int = DEFAULT_HASH_SIZE
    last_folder: str = ""
    window_size: tuple = (1200, 800)
    window_position: Optional[tuple] = None
    theme: str = DEFAULT_THEME

    @classmethod
    def get_preferences_path(cls) -> Path:
        """
        Get the path to the preferences file.

        Returns:
            Path: Path to preferences.json in user's home directory
        """
        # Use user's home directory for cross-platform compatibility
        prefs_dir = Path.home() / ".phototwin"
        prefs_file = prefs_dir / "preferences.json"
        return prefs_file

    @classmethod
    def load(cls) -> "UserPreferences":
        """
        Load user preferences from file.

        If the preferences file doesn't exist or is invalid, returns
        default preferences.

        Returns:
            UserPreferences: Loaded or default preferences
        """
        prefs_file = cls.get_preferences_path()

        if not prefs_file.exists():
            notifier.info("No preferences file found, using defaults")
            return cls()

        try:
            with open(prefs_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validate theme - ensure it's a valid ttkbootstrap theme
            valid_themes = [
                'darkly', 'cyborg', 'superhero', 'solar',  # Dark themes
                'flatly', 'litera', 'minty', 'pulse', 'sandstone', 'yeti'  # Light themes
            ]
            if 'theme' in data and data['theme'] not in valid_themes:
                notifier.warning(f"Invalid theme '{data['theme']}', using default 'darkly'")
                data['theme'] = 'darkly'

            # notifier.info(f"Loaded preferences from {prefs_file}")
            return cls(**data)

        except json.JSONDecodeError as e:
            notifier.warning("Invalid preferences file format, using defaults")
            return cls()
        except TypeError as e:
            notifier.warning("Incompatible preferences format, using defaults")
            return cls()
        except Exception as e:
            notifier.error("Error loading preferences", exception=e)
            return cls()

    def save(self) -> bool:
        """
        Save user preferences to file.

        Creates the preferences directory if it doesn't exist.

        Returns:
            bool: True if save successful, False otherwise
        """
        prefs_file = self.get_preferences_path()

        try:
            # Create directory if it doesn't exist
            prefs_file.parent.mkdir(parents=True, exist_ok=True)

            # Save preferences
            with open(prefs_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self), f, indent=2)

            notifier.info(f"Saved preferences to {prefs_file}")
            return True

        except PermissionError as e:
            notifier.error(f"Permission denied saving preferences", exception=e)
            return False
        except Exception as e:
            notifier.error(f"Error saving preferences", exception=e)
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

        # Validate last_folder exists (if specified)
        if self.last_folder and not Path(self.last_folder).exists():
            notifier.warning(f"Last folder no longer exists: {self.last_folder}")
            self.last_folder = ""  # Reset to empty

        return True

    def reset_to_defaults(self):
        """Reset all preferences to default values."""
        defaults = UserPreferences()
        self.threshold = defaults.threshold
        self.hash_size = defaults.hash_size
        self.last_folder = defaults.last_folder
        self.window_size = defaults.window_size
        self.window_position = defaults.window_position
        self.theme = defaults.theme
        notifier.info("Reset preferences to defaults")
