#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXIF reading module for PhotoTwin Application

Handles reading EXIF metadata from images using multiple methods.
"""

import os
from datetime import datetime

import exifread
from PIL import Image
from PIL.ExifTags import TAGS

from src.config.constants import EXIF_DATE_TAGS, PIL_EXIF_DATE_KEYS
from src.utils.app_notifier import notifier

# from .exceptions import ExifReadError


class ExifReader:
    """Class for reading EXIF metadata from images"""

    DATE_FORMAT = '%Y:%m:%d %H:%M:%S'

    @classmethod
    def get_image_shooting_date(cls, image_path):
        """
        Retrieves the shooting date of an image by checking multiple sources.

        Tries in order:
        1. EXIF data using exifread library
        2. EXIF data using PIL/Pillow
        3. File modification time (fallback)

        Args:
            image_path (str): Path to the image

        Returns:
            datetime: Shooting date or modification date if EXIF not available
        """
        try:
            # Try exifread first
            date = cls._read_with_exifread(image_path)
            if date:
                return date

            # Try PIL as fallback
            date = cls._read_with_pil(image_path)
            if date:
                return date

            # Last resort: file modification time
            return cls._fallback_to_mtime(image_path)

        except FileNotFoundError as e:
            notifier.error(f"Image file not found: {image_path}", exception=e)
            raise
        except Exception as e:
            notifier.warning(
                f"Error reading EXIF date for {os.path.basename(image_path)}. {e}")
            return cls._fallback_to_mtime(image_path)

    @classmethod
    def _read_with_exifread(cls, image_path):
        """
        Read EXIF date using exifread library.

        Args:
            image_path (str): Path to the image

        Returns:
            datetime or None: Date if found, None otherwise
        """
        try:
            with open(image_path, 'rb') as f:
                tags = exifread.process_file(f, details=False)

                # Check all possible EXIF date tags
                for tag in EXIF_DATE_TAGS:
                    if tag in tags:
                        try:
                            date_str = str(tags[tag])
                            return datetime.strptime(date_str, cls.DATE_FORMAT)
                        except ValueError:
                            continue

            return None

        except Exception as e:
            notifier.debug(
                f"EXIF reading with exifread failed for {os.path.basename(image_path)}: {e}")
            return None

    @classmethod
    def _read_with_pil(cls, image_path):
        """
        Read EXIF date using PIL/Pillow library.

        Args:
            image_path (str): Path to the image

        Returns:
            datetime or None: Date if found, None otherwise
        """
        try:
            with Image.open(image_path) as img:
                if hasattr(img, '_getexif'):
                    exif = img._getexif()
                    if exif:
                        # Convert EXIF IDs to readable names
                        exif = {TAGS.get(k, k): v for k, v in exif.items()}

                        # Check all possible EXIF date keys
                        for key in PIL_EXIF_DATE_KEYS:
                            if key in exif:
                                try:
                                    date_str = str(exif[key])
                                    return datetime.strptime(date_str, cls.DATE_FORMAT)
                                except ValueError:
                                    continue

            return None

        except Exception as e:
            notifier.debug(
                f"EXIF reading with PIL failed for {os.path.basename(image_path)}: {e}")
            return None

    @staticmethod
    def _fallback_to_mtime(image_path):
        """
        Fallback to file modification time when EXIF is not available.

        Args:
            image_path (str): Path to the image

        Returns:
            datetime: File modification time
        """
        return datetime.fromtimestamp(os.path.getmtime(image_path))
