#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Similarity Analysis Hash Processor for PhotoTwin Application

Handles perceptual hash calculation for images with parallel processing.
Separated from comparison logic for better architecture.
"""

from concurrent.futures import ThreadPoolExecutor

import imagehash
from PIL import Image

from src.utils.app_notifier import notifier


class SimilarityAnalysisHashProcessor:
    """
    Processes images to calculate perceptual hashes with parallel processing.

    This class is responsible ONLY for hash calculation, not comparison.
    Comparison logic is handled by SimilarityAnalysisComparator.

    Methods:
        compute_image_hash(image_path, hash_size): Computes the hash of a given image.
        parallel_process_image_hashes(image_paths, hash_size, max_workers=None): Processes image
                                                                                hashes in parallel.
    """

    @staticmethod
    def compute_image_hash(image_path, hash_size):
        """
        Compute the hash of a given image.

        Args:
            image_path (str): The path to the image.
            hash_size (int): The size for resizing images before hashing.

        Returns:
            tuple: (image_path, imagehash.ImageHash) or (image_path, None) if error.
        """
        try:
            # notifier.debug(f"Computing hash for: {image_path}")
            image = Image.open(image_path)
            image = image.resize((hash_size, hash_size),
                                 Image.Resampling.LANCZOS)
            image_hash = imagehash.phash(image)
            return image_path, image_hash
        except FileNotFoundError as e:
            notifier.error(f"Image file not found: {image_path}", exception=e)
            return image_path, None
        except Exception as e:
            notifier.error(
                f"Error computing hash for {image_path}", exception=e)
            return image_path, None

    def parallel_process_image_hashes(self, image_paths, hash_size, max_workers=None):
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
            # notifier.debug(f"Processes in parallel images: {image_paths}")
            hashes = {}
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                results = executor.map(
                    lambda path: self.compute_image_hash(path, hash_size),
                    image_paths
                )
                for path, hash_val in results:
                    hashes[path] = hash_val
            return hashes
        except Exception as e:
            notifier.error("Error processing images in parallel", exception=e)
            return {}
