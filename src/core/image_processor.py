#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image processing module for PhotoTwin Application

Handles image hash calculation and similarity comparison.
"""

from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import imagehash

from src.utils.exceptions import ImageHashError, ImageProcessingError
from src.utils.logger import logger
from src.utils.app_notifier import notifier


class ImageProcessor:
    """
    Class for processing images and calculating similarity.
    """

    @staticmethod
    def calculate_image_hash(image_path, hash_size):
        """
        Calculates the hash of a given image.

        Args:
            image_path (str): The path to the image.
            hash_size (int): The size for resizing images before hashing.

        Returns:
            tuple: (image_path, imagehash.ImageHash) or (image_path, None) if error.
        """
        try:
            notifier.debug(f"Calculating hash for: {image_path}")
            image = Image.open(image_path)
            image = image.resize((hash_size, hash_size), Image.LANCZOS)
            image_hash = imagehash.phash(image)
            return image_path, image_hash
        except FileNotFoundError as e:
            notifier.error(f"Image file not found: {image_path}", exception=e)
            return image_path, None
        except Exception as e:
            notifier.error(f"Error calculating hash for {image_path}", exception=e)
            return image_path, None

    @staticmethod
    def calculate_similarity_score(hash1, hash2):
        """
        Calculates the similarity score between two image hashes.

        Args:
            hash1 (imagehash.ImageHash): The first hash.
            hash2 (imagehash.ImageHash): The second hash.

        Returns:
            float: The normalized similarity score between 0 and 100 (percentage).
        """
        try:
            notifier.debug("Calculating similarity score...")
            return 100 - ((hash1 - hash2) / len(hash1.hash) ** 2) * 100
        except Exception as e:
            notifier.error("Error calculating similarity score", exception=e)
            return 0.0

    def process_images_in_parallel(self, image_paths, hash_size, max_workers=None):
        """
        Processes images in parallel to calculate their hashes using ThreadPoolExecutor.

        ThreadPoolExecutor is used instead of multiprocessing.Pool because:
        - 4-5x faster for image hash calculation (I/O + light CPU work)
        - Lower overhead, especially on Windows
        - Better integration with threading-based UI
        - Simpler cross-platform compatibility

        Args:
            image_paths (list): List of image paths.
            hash_size (int): The size for resizing images before hashing.
            max_workers (int, optional): Maximum number of threads.
                                        If None, defaults to min(32, cpu_count + 4).

        Returns:
            dict: A dictionary of image paths and their hashes.
        """
        try:
            notifier.debug(f"Processes in parallel images: {image_paths}")
            hashes = {}
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                results = executor.map(
                    lambda path: self.calculate_image_hash(path, hash_size),
                    image_paths
                )
                for path, hash_val in results:
                    hashes[path] = hash_val
            return hashes
        except Exception as e:
            notifier.error("Error processing images in parallel", exception=e)
            return {}
