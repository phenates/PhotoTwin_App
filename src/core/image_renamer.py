#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image renaming module for PhotoTwin Application

Handles renaming images based on their EXIF date or modification date.
"""

import os
from datetime import datetime
import exifread
from PIL import Image
from PIL.ExifTags import TAGS

from src.config.constants import EXIF_DATE_TAGS, PIL_EXIF_DATE_KEYS


class ImageRenamer:
    """Class for managing image renaming based on their shooting date"""

    @staticmethod
    def get_image_date(image_path):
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
            # First attempt with exifread
            with open(image_path, 'rb') as f:
                tags = exifread.process_file(f, details=False)

                # Check all possible EXIF date tags
                for tag in EXIF_DATE_TAGS:
                    if tag in tags:
                        try:
                            date_str = str(tags[tag])
                            return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
                        except ValueError:
                            continue

            # Second attempt with PIL if exifread fails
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
                                        return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
                                    except ValueError:
                                        continue

            except Exception as e:
                print(f"Error reading EXIF with PIL: {e}")

            # Last resort: use file modification time
            return datetime.fromtimestamp(os.path.getmtime(image_path))

        except Exception as e:
            print(f"Error reading date for {os.path.basename(image_path)}: {e}")
            return datetime.fromtimestamp(os.path.getmtime(image_path))

    @staticmethod
    def rename_image(image_path, suffix=""):
        """
        Renames an image with the shooting date and an optional suffix.

        Args:
            image_path (str): Path to the image to rename
            suffix (str): Optional suffix to add to the filename

        Returns:
            tuple: (success: bool, message: str) where message is the new path or error message
        """
        date = ImageRenamer.get_image_date(image_path)
        if not date:
            return False, "Unable to retrieve the image date"

        # Create the new filename
        base_name = date.strftime('%Y-%m-%d_%H-%M')
        if suffix:
            base_name += f"_{suffix}"

        # Get the original file extension
        _, ext = os.path.splitext(image_path)

        # Check if the file already exists and add a number if necessary
        counter = 0
        while True:
            if counter == 0:
                new_name = f"{base_name}{ext}"
            else:
                new_name = f"{base_name}_{counter}{ext}"

            new_path = os.path.join(os.path.dirname(image_path), new_name)
            if not os.path.exists(new_path):
                break
            counter += 1

        try:
            os.rename(image_path, new_path)
            return True, new_path
        except Exception as e:
            return False, f"Error renaming: {str(e)}"

    @staticmethod
    def rename_folder(folder_path, suffix=""):
        """
        Renames all images in a folder.

        Args:
            folder_path (str): Path to the folder containing images
            suffix (str): Optional suffix to add to all filenames

        Returns:
            list: List of tuples (filename, success, message) for each processed file
        """
        results = []
        for filename in os.listdir(folder_path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                image_path = os.path.join(folder_path, filename)
                success, message = ImageRenamer.rename_image(image_path, suffix)
                results.append((filename, success, message))
        return results
