#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File utility functions for PhotoTwin Application

Handles file operations like moving, copying, etc.
"""

import shutil
import os
from .exceptions import FileOperationError
from .logger import logger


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
            FileOperationError: If the file move operation fails.
            FileNotFoundError: If source file doesn't exist.
            PermissionError: If insufficient permissions.
        """
        # Validate source exists
        if not os.path.exists(src):
            error_msg = f"Source file not found: {src}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)

        try:
            logger.debug(f"Moving file: {src} -> {dest}")
            shutil.move(src, dest)
            logger.info(f"Successfully moved: {os.path.basename(src)}")
        except PermissionError as e:
            error_msg = f"Permission denied moving file from {src} to {dest}"
            logger.error(error_msg, exc_info=True)
            raise PermissionError(error_msg) from e
        except Exception as e:
            error_msg = f"Failed to move file from {src} to {dest}: {e}"
            logger.error(error_msg, exc_info=True)
            raise FileOperationError(error_msg) from e
