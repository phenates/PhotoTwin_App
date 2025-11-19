#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image Comparison Worker for PhotoTwin Application

Background worker thread for non-blocking image comparison.
"""

import os
import threading
from queue import Queue
from typing import Callable, Optional, List, Tuple

from src.config.constants import SUPPORTED_IMAGE_FORMATS
from src.core.image_processor import ImageProcessor
from src.utils.app_notifier import notifier


class ImageComparisonWorker(threading.Thread):
    """
    Background worker thread for image comparison.

    This worker runs image comparison in a separate thread to prevent
    the UI from freezing during long operations.
    """

    def __init__(
        self,
        image_folder: str,
        threshold: float,
        hash_size: int,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        duplicate_callback: Optional[Callable[[str, str, float], bool]] = None,
        completion_callback: Optional[Callable[[], None]] = None
    ):
        """
        Initialize the image comparison worker.

        Args:
            image_folder: Path to folder containing images
            threshold: Similarity threshold percentage
            hash_size: Hash resolution size
            progress_callback: Called with (current, total) for progress updates
            duplicate_callback: Called with (img1, img2, similarity) when duplicate found.
                               Should return True to continue, False to stop.
            completion_callback: Called when comparison is complete
        """
        super().__init__(daemon=True)

        self.image_folder = image_folder
        self.threshold = threshold
        self.hash_size = hash_size

        self.progress_callback = progress_callback
        self.duplicate_callback = duplicate_callback
        self.completion_callback = completion_callback

        self.image_processor = ImageProcessor()

        # Thread control
        self._stop_event = threading.Event()
        self._paused_event = threading.Event()

        # Results
        self.duplicates_found = []
        self.error = None

    def run(self):
        """Main worker thread execution."""
        try:
            self._compare_images()
        except Exception as e:
            self.error = e
            notifier.error("Error in worker thread", exception=e)
        finally:
            if self.completion_callback:
                self.completion_callback()

    def _compare_images(self):
        """Compare all images in the folder."""
        # Get all image paths
        image_paths = self._get_image_paths()
        if not image_paths:
            return

        total_images = len(image_paths)

        # Calculate hashes
        if self._stop_event.is_set():
            return

        hashes = self.image_processor.process_images_in_parallel(
            image_paths,
            self.hash_size
        )

        # Compare images
        compared_pairs = set()

        for i, filename in enumerate(image_paths):
            # Check if stopped
            if self._stop_event.is_set():
                notifier.info("Worker thread stopped by user")
                return

            # Check if paused
            while self._paused_event.is_set() and not self._stop_event.is_set():
                threading.Event().wait(0.1)

            if not filename.lower().endswith(SUPPORTED_IMAGE_FORMATS):
                continue

            image_hash = hashes.get(filename)
            if image_hash is None:
                continue

            # Find duplicates for this image
            should_continue = self._find_duplicates_for_image(
                filename,
                image_hash,
                image_paths,
                hashes,
                compared_pairs,
                i
            )

            if not should_continue:
                return

            # Update progress
            if self.progress_callback:
                self.progress_callback(i + 1, total_images)

    def _get_image_paths(self) -> List[str]:
        """
        Get all image paths from the folder.

        Returns:
            List of image paths
        """
        try:
            return [
                os.path.join(self.image_folder, f)
                for f in os.listdir(self.image_folder)
                if f.lower().endswith(SUPPORTED_IMAGE_FORMATS)
            ]
        except Exception as e:
            notifier.error(f"Error getting image paths", exception=e)
            return []

    def _find_duplicates_for_image(
        self,
        filename: str,
        image_hash,
        image_paths: List[str],
        hashes: dict,
        compared_pairs: set,
        current_index: int
    ) -> bool:
        """
        Find duplicates for a specific image.

        Args:
            filename: Current image filename
            image_hash: Hash of current image
            image_paths: All image paths
            hashes: All image hashes
            compared_pairs: Set of already compared pairs
            current_index: Index of current image

        Returns:
            True to continue processing, False to stop
        """
        for j, existing_filename in enumerate(image_paths):
            if j <= current_index:
                continue

            if self._stop_event.is_set():
                return False

            # Skip if already compared
            if (filename, existing_filename) in compared_pairs or \
               (existing_filename, filename) in compared_pairs:
                continue

            compared_pairs.add((filename, existing_filename))
            existing_hash = hashes.get(existing_filename)

            if existing_hash is None:
                continue

            # Calculate similarity
            similarity_score = self.image_processor.calculate_similarity_score(
                image_hash,
                existing_hash
            )

            notifier.info(
                f"Comparing {os.path.basename(filename)} with "
                f"{os.path.basename(existing_filename)}: "
                f"Similarity Score = {similarity_score:.2f}%"
            )

            # If similar enough, notify callback
            if similarity_score >= self.threshold:
                self.duplicates_found.append(
                    (filename, existing_filename, similarity_score)
                )

                if self.duplicate_callback:
                    # Callback should return True to continue, False to stop
                    should_continue = self.duplicate_callback(
                        filename,
                        existing_filename,
                        similarity_score
                    )
                    if not should_continue:
                        return False

        return True

    def stop(self):
        """Stop the worker thread."""
        self._stop_event.set()

    def pause(self):
        """Pause the worker thread."""
        self._paused_event.set()

    def resume(self):
        """Resume the worker thread."""
        self._paused_event.clear()

    def is_stopped(self) -> bool:
        """Check if worker is stopped."""
        return self._stop_event.is_set()

    def is_paused(self) -> bool:
        """Check if worker is paused."""
        return self._paused_event.is_set()
