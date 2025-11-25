#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image renaming module for PhotoTwin Application

Handles renaming images based on their EXIF date or modification date.
"""

import os

from src.utils.app_notifier import notifier
from src.utils.exif_reader import ExifReader


class ImageRenamer:
    """
    Class for managing image renaming based on their shooting date.

    This class provides methods to retrieve the shooting date of an image,
    rename an image with the shooting date and an optional suffix, and
    rename all images in a folder.

    Methods:
        _get_image_shooting_date(image_path): Retrieves the shooting date of an image.
        _rename_image_with_date(image_path, suffix=""): Renames an image with the shooting date and
          an optional suffix.
        _rename_images_in_folder(folder_path, suffix=""): Renames all images in a folder.
    """

    @staticmethod
    def _get_image_shooting_date(image_path):
        """
        Retrieves the shooting date of an image.

        Args:
            image_path (str): Path to the image

        Returns:
            datetime: Shooting date or modification date if EXIF not available
        """
        return ExifReader.get_image_shooting_date(image_path)

    @staticmethod
    def _rename_image_with_date(image_path, suffix=""):
        """
        Renames an image with the shooting date and an optional suffix.

        Args:
            image_path (str): Path to the image to rename
            suffix (str): Optional suffix to add to the filename

        Returns:
            tuple: (success: bool, message: str) where message is the new path or error message
        """
        date = ExifReader.get_image_shooting_date(image_path)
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
            return True, new_name
        except OSError as e:
            return False, f"Error renaming: {str(e)}"

    @staticmethod
    def _rename_images_in_folder(folder_path, suffix=""):
        """
        Renames all images in a folder recursively.

        Scans the root folder and all subdirectories for images to rename.
        Archive folders (_archive_twins) are automatically skipped.

        Args:
            folder_path (str): Path to the root folder containing images
            suffix (str): Optional suffix to add to all filenames

        Returns:
            list: List of tuples (filename, success, message) for each processed file
        """
        results = []
        notifier.info(f"Start renaming images recursively: {folder_path}")

        # Walk through all directories recursively
        for root, dirs, files in os.walk(folder_path):
            # Skip archive folders
            dirs[:] = [d for d in dirs if d != '_archive_twins']

            # Process all image files in this directory
            for filename in files:
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    image_path = os.path.join(root, filename)
                    success, message = ImageRenamer._rename_image_with_date(
                        image_path, suffix)
                    # Store relative path for better tracking
                    relative_path = os.path.relpath(image_path, folder_path)
                    results.append((relative_path, success, message))

        return results
