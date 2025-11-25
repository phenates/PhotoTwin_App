#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Similarity Analysis Hash Processor for PhotoTwin Application

Handles perceptual hash calculation for images with parallel processing.
Separated from comparison logic for better architecture.
"""

import os
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import imagehash
from PIL import Image

from src.utils.app_notifier import notifier


class SimilarityAnalysisHashProcessor:
    """
    Processes images to calculate perceptual hashes with parallel processing.

    This class is responsible ONLY for hash calculation, not comparison.
    Comparison logic is handled by SimilarityAnalysisComparator.

    The hash calculation is cached using LRU cache based on (file_path, file_mtime, hash_size)
    to avoid recalculating hashes for unchanged images.

    Methods:
        compute_image_hash(image_path, hash_size): Computes the hash of a given image.
        parallel_process_image_hashes(image_paths, hash_size, max_workers=None): Processes image
                                                                                hashes in parallel.
    """

    def __init__(self):
        """Initialize the hash processor with cache."""
        # Initialize cache statistics
        self._cache_hits = 0
        self._cache_misses = 0

    @lru_cache(maxsize=2048)
    def _compute_image_hash_cached(self, image_path, file_mtime, hash_size):
        """
        Compute the hash of a given image with caching.

        The cache key includes file modification time to detect file changes.

        Args:
            image_path (str): The path to the image.
            file_mtime (float): File modification time (used for cache invalidation).
            hash_size (int): The size for resizing images before hashing.

        Returns:
            imagehash.ImageHash or None if error.
        """
        try:
            image = Image.open(image_path)
            image = image.resize((hash_size, hash_size),
                                 Image.Resampling.LANCZOS)
            image_hash = imagehash.phash(image)
            return image_hash
        except FileNotFoundError as e:
            notifier.error(f"Image file not found: {image_path}", exception=e)
            return None
        except Exception as e:
            notifier.error(
                f"Error computing hash for {image_path}", exception=e)
            return None

    def compute_image_hash(self, image_path, hash_size):
        """
        Compute the hash of a given image with cache support.

        Args:
            image_path (str): The path to the image.
            hash_size (int): The size for resizing images before hashing.

        Returns:
            tuple: (image_path, imagehash.ImageHash) or (image_path, None) if error.
        """
        try:
            # Get file modification time for cache key
            file_mtime = os.path.getmtime(image_path)

            # Check cache info before calling
            cache_info_before = self._compute_image_hash_cached.cache_info()

            # Compute hash (with caching)
            image_hash = self._compute_image_hash_cached(
                image_path, file_mtime, hash_size)

            # Track cache statistics
            cache_info_after = self._compute_image_hash_cached.cache_info()
            if cache_info_after.hits > cache_info_before.hits:
                self._cache_hits += 1
            else:
                self._cache_misses += 1

            return image_path, image_hash
        except Exception as e:
            notifier.error(
                f"Error accessing file {image_path}", exception=e)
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
            # Reset statistics for this batch
            self._cache_hits = 0
            self._cache_misses = 0

            hashes = {}
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                results = executor.map(
                    lambda path: self.compute_image_hash(path, hash_size),
                    image_paths
                )
                for path, hash_val in results:
                    hashes[path] = hash_val

            # Log cache statistics
            total = self._cache_hits + self._cache_misses
            if total > 0:
                hit_rate = (self._cache_hits / total) * 100
                notifier.debug(
                    f"Hash cache: {self._cache_hits}/{total} hits ({hit_rate:.1f}% hit rate)"
                )

            return hashes
        except Exception as e:
            notifier.error("Error processing images in parallel", exception=e)
            return {}

    def get_cache_info(self):
        """
        Get cache information for debugging.

        Returns:
            dict: Cache statistics including hits, misses, size, and maxsize.
        """
        cache_info = self._compute_image_hash_cached.cache_info()
        return {
            'hits': cache_info.hits,
            'misses': cache_info.misses,
            'size': cache_info.currsize,
            'maxsize': cache_info.maxsize
        }

    def clear_cache(self):
        """Clear the hash cache."""
        self._compute_image_hash_cached.cache_clear()
        self._cache_hits = 0
        self._cache_misses = 0
        notifier.info("Hash cache cleared")
