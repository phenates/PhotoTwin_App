#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image renaming module for PhotoTwin Application

Handles renaming images based on their EXIF date or modification date.
"""

import os
from datetime import datetime

from src.utils.exif_reader import ExifReader


class ImageRenamer:
    """Class for managing image renaming based on their shooting date"""

    @staticmethod
    def get_image_date(image_path):
        """
        Retrieves the shooting date of an image.

        Args:
            image_path (str): Path to the image

        Returns:
            datetime: Shooting date or modification date if EXIF not available
        """
        return ExifReader.get_image_date(image_path)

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
            return True, new_name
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
