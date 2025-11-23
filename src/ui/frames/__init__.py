#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI Frames Package

This package contains the main frames for different functionalities.
"""

from .welcome_frame import WelcomeFrame
from .similarity_frame import SimilarityFrame
from .rename_frame import RenameFrame
from .settings_frame import SettingsFrame

__all__ = [
    'WelcomeFrame',
    'SimilarityFrame',
    'RenameFrame',
    'SettingsFrame'
]
