#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File utility functions for PhotoTwin Application

Handles file operations like moving, copying, etc.
"""

import shutil


class FileUtils:
    """
    Utility class for various file operations.
    """

    @staticmethod
    def move_file(src, dest):
        """
        Moves a file from source to destination.

        Args:
            src (str): The source file path.
            dest (str): The destination file path.

        Raises:
            Exception: If the file move operation fails.
        """
        try:
            shutil.move(src, dest)
        except Exception as e:
            print(f"Error moving file from {src} to {dest}: {e}")
            raise
