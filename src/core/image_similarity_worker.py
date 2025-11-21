#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image Comparison Worker for PhotoTwin Application

Background worker thread for non-blocking image comparison.
"""

import os
import threading
from typing import Callable, List, Optional

from src.config.constants import SUPPORTED_IMAGE_FORMATS
from src.core.image_hash_processor import ImageHashProcessor
from src.utils.app_notifier import notifier


class ImageSimilarityWorker(threading.Thread):
    """
    Background worker thread for image similarity comparison.

    This worker runs image similarity comparison in a separate thread to prevent
    the UI from freezing during long operations. It handles the similarity comparison
    of images based on their hashes and manages the progress and results
    of the comparison process.

    Attributes:
        image_folder (str): Path to the folder containing images.
        threshold (float): Similarity threshold percentage.
        hash_size (int): Hash resolution size. 
        progress_callback (Optional[Callable[[int, int], None]]): Called with (current, total) for
            progress updates.
        similar_pair_callback (Optional[Callable[[str, str, float], bool]]): Called with
            (img1, img2, similarity) when a duplicate is found.
            Should return True to continue, False to stop.
        completion_callback (Optional[Callable[[], None]]): Called when the comparison is complete.

    Methods:
        run(): Main worker thread execution.
        _compare_images(): Compares all images in the folder.
        _retrieve_image_file_paths(): Gets all image paths from the folder.
        _find_and_handle_duplicates_for_image(filename, image_hash, image_paths, hashes,
            analyzed_pairs, current_index): Finds duplicates for a specific image.
        stop(): Stops the worker thread.
        pause(): Pauses the worker thread.
        resume(): Resumes the worker thread.
        is_stopped(): Checks if the worker is stopped.
        is_paused(): Checks if the worker is paused.
    """

    def __init__(
        self,
        image_folder: str,
        threshold: float,
        hash_size: int,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        # similar_pair_callback: UNUSED in current workflow
        similar_pair_callback: Optional[Callable[[
            str, str, float], bool]] = None,
        completion_callback: Optional[Callable[[], None]] = None
    ):
        """
        Initialize the image similarity comparison worker.

        Args:
            image_folder: Path to folder containing images
            threshold: Similarity threshold percentage
            hash_size: Hash resolution size
            progress_callback: Called with (current, total) for progress updates
            similar_pair_callback: Called with (img1, img2, similarity) when duplicate found.
                               Should return True to continue, False to stop.
            completion_callback: Called when similarity comparison is complete
        """
        super().__init__(daemon=True)

        self.image_folder = image_folder
        self.threshold = threshold
        self.hash_size = hash_size

        self.progress_callback = progress_callback
        self.similar_pair_callback = similar_pair_callback
        self.completion_callback = completion_callback

        self.image_hash_processor = ImageHashProcessor()

        # Thread control
        self._stop_event = threading.Event()
        self._paused_event = threading.Event()

        # Results
        self.similar_pairs_found = []
        self.error = None

    def run(self):
        """Main worker thread execution."""
        try:
            self._analyze_image_similarity()
        except Exception as e:
            self.error = e
            notifier.error(
                "Error in similarity comparison worker thread", exception=e)
        finally:
            if self.completion_callback:
                self.completion_callback()

    def _analyze_image_similarity(self):
        """
        Analyzes similarity of all images in the folder (Phase 1: Analysis).

        This method retrieves all image paths, calculates their hashes, and analyzes them
        to find similar pairs. It updates the progress and handles pausing and stopping of
        the worker thread.
        """
        # Get all image paths
        image_paths = self._retrieve_image_file_paths()
        if not image_paths:
            return

        total_images = len(image_paths)

        # Calculate hashes
        if self._stop_event.is_set():
            return

        hashes = self.image_hash_processor.parallel_process_image_hashes(
            image_paths,
            self.hash_size
        )

        # Compare images
        analyzed_pairs = set()

        for i, filename in enumerate(image_paths):
            # Check if stopped
            if self._stop_event.is_set():
                notifier.info("Worker thread stopped by user")
                return

            # Check if paused
            pause_event = threading.Event()
            while self._paused_event.is_set() and not self._stop_event.is_set():
                pause_event.wait(0.1)

            if not filename.lower().endswith(SUPPORTED_IMAGE_FORMATS):
                continue

            image_hash = hashes.get(filename)
            if image_hash is None:
                continue

            # Find duplicates for this image
            should_continue = self._find_and_handle_duplicates_for_image(
                filename,
                image_hash,
                image_paths,
                hashes,
                analyzed_pairs,
                i
            )

            if not should_continue:
                return

            # Update progress
            if self.progress_callback:
                self.progress_callback(i + 1, total_images)

    def _retrieve_image_file_paths(self) -> List[str]:
        """
        Retrieves all image file paths from the folder.

        Returns:
            List[str]: List of image file paths.
        """
        try:
            return [
                os.path.join(self.image_folder, f)
                for f in os.listdir(self.image_folder)
                if f.lower().endswith(SUPPORTED_IMAGE_FORMATS)
            ]
        except Exception as e:
            notifier.error("Error getting image paths", exception=e)
            return []

    def _find_and_handle_duplicates_for_image(
        self,
        filename: str,
        image_hash,
        image_paths: List[str],
        hashes: dict,
        analyzed_pairs: set,
        current_index: int
    ) -> bool:
        """
        Finds and handles duplicates for a specific image.

        Args:
            filename (str): Current image filename.
            image_hash: Hash of the current image.
            image_paths (List[str]): List of all image file paths.
            hashes (dict): Dictionary of all image hashes.
            analyzed_pairs (set): Set of already compared pairs.
            current_index (int): Index of the current image.

        Returns:
            bool: True to continue processing, False to stop.
        """
        for j, existing_filename in enumerate(image_paths):
            if j <= current_index:
                continue

            if self._stop_event.is_set():
                return False

            # Skip if already compared
            if (filename, existing_filename) in analyzed_pairs or \
               (existing_filename, filename) in analyzed_pairs:
                continue

            analyzed_pairs.add((filename, existing_filename))
            existing_hash = hashes.get(existing_filename)

            if existing_hash is None:
                continue

            # Calculate similarity
            similarity_score = self.image_hash_processor.determine_similarity_score(
                image_hash,
                existing_hash
            )

            notifier.debug(
                f"Comparing {os.path.basename(filename)} with "
                f"{os.path.basename(existing_filename)}: "
                f"Similarity Score = {similarity_score:.2f}%"
            )

            # If similar enough, store for batch processing
            if similarity_score >= self.threshold:
                notifier.info(
                    f"Similar images find ({similarity_score:.1f}%): "
                    f"{os.path.basename(filename)} with "
                    f"{os.path.basename(existing_filename)}"
                )
                self.similar_pairs_found.append(
                    (filename, existing_filename, similarity_score)
                )
                # Note: No callback during analysis phase for non-blocking workflow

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
