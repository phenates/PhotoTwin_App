#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Similarity Process Controller for PhotoTwin Application

This module provides the SimilarityProcessController class that orchestrates
the entire similarity detection workflow, managing the transition between
analysis and interactive review phases.
"""

import os
import time
from typing import Dict, List, Optional, Tuple

from src.config.constants import ARCHIVE_FOLDER_NAME, SUPPORTED_IMAGE_FORMATS
from src.core.similarity_analysis_comparator import SimilarityAnalysisComparator
from src.core.similarity_analysis_hash_processor import SimilarityAnalysisHashProcessor
from src.utils.app_notifier import notifier
from src.utils.file_utils import FileUtils


class SimilarityProcessController:
    """
    Controls the entire similarity workflow (Phase 1: Analysis + Phase 2: Review).

    REFACTORED ARCHITECTURE:
    - Hash calculation moved to Controller level (persistent LRU caching)
    - SimilarityAnalysisHashProcessor: Singleton for hash calculation
    - SimilarityAnalysisComparator: Worker thread for comparison only

    This controller orchestrates the similarity detection process, managing
    the transition between analysis and interactive review phases.

    Attributes:
        app_window: Main application window (for UI callbacks)
        ui_frame: UI frame for displaying images and updates
        image_folder: Path to folder containing images
        threshold: Similarity threshold percentage
        hash_size: Hash resolution size
        hash_processor: Shared hash processor (persistent LRU cache)

        # Phase 1 state
        analysis_worker: Background comparator thread

        # Phase 2 state
        similar_pairs: List of (img1, img2, similarity) tuples
        review_index: Current review position
        review_stopped: Flag for early termination

        # Process state
        state: 'idle' | 'analyzing' | 'reviewing'
    """

    def __init__(self, app_window, ui_frame, image_folder: str,
                 threshold: float, hash_size: int, file_utils: FileUtils,
                 use_kdtree_optimization: bool = False,
                 hash_processor: Optional[SimilarityAnalysisHashProcessor] = None):
        """
        Initialize the similarity process controller.

        Args:
            app_window: Main application window
            ui_frame: SimilarityFrame instance (UI component)
            image_folder: Path to folder containing images
            threshold: Similarity threshold percentage (0-100)
            hash_size: Hash resolution size (typically 8 or 16)
            file_utils: File utilities instance
            use_kdtree_optimization: If True, use K-d Tree (O(n log n)) instead of Classic (O(n²))
            hash_processor: Shared hash processor instance. If None, creates new one.
                           Sharing ensures persistent LRU cache across multiple analyses.
        """
        # Dependencies
        self.app_window = app_window
        self.ui_frame = ui_frame
        self.image_folder = image_folder
        self.threshold = threshold
        self.hash_size = hash_size
        self.file_utils = file_utils
        self.use_kdtree_optimization = use_kdtree_optimization

        # Hash processor (singleton pattern for persistent caching)
        self.hash_processor = hash_processor or SimilarityAnalysisHashProcessor()

        # State
        self.state = 'idle'
        self.analysis_worker: Optional[SimilarityAnalysisComparator] = None

        # Phase 2 review state
        self.similar_pairs = None
        self.review_index = 0
        self.review_stopped = False

        # History tracking for "Previous" functionality
        # List of (index, archived_image_path or None)
        self.review_history = []

        # Pending Tkinter callbacks (for cleanup on shutdown)
        self._pending_callbacks = []

        # Performance metrics
        self._hash_calculation_time = 0.0
        self._analysis_time = 0.0

        # Process statistics
        self._total_images_analyzed = 0
        self._total_duplicates_found = 0
        self._images_archived = 0
        self._start_time = 0.0

        # Archive tracking (for summary with clickable links)
        self._archive_folders = {}  # {archive_path: count}

    # ==================== PUBLIC API ====================

    def cleanup(self) -> None:
        """
        Clean up resources and cancel pending callbacks.

        Should be called when the application is closing to prevent
        "invalid command name" errors from pending Tkinter callbacks.
        """
        # Cancel all pending Tkinter callbacks
        for callback_id in self._pending_callbacks:
            try:
                self.app_window.after_cancel(callback_id)
            except Exception:
                pass  # Ignore errors if callback already executed or window destroyed
        self._pending_callbacks.clear()

        # Stop any running analysis
        if self.state in ('analyzing', 'reviewing'):
            self.stop()

    def _schedule_callback(self, delay_ms: int, callback) -> str:
        """
        Schedule a Tkinter callback and track it for cleanup.

        Args:
            delay_ms: Delay in milliseconds
            callback: Function to call

        Returns:
            Callback ID (can be used with after_cancel)
        """
        callback_id = self.app_window.after(delay_ms, callback)
        self._pending_callbacks.append(callback_id)
        return callback_id

    def start(self):
        """
        Start Phase 1: Analysis.

        Initiates the similarity search process by validating inputs,
        configuring the UI, and starting a background worker thread.
        """
        # Prevent starting if already processing
        if self.state != 'idle':
            notifier.warning("Image comparison is already in progress.",
                             show_dialog=True
                             )
            return

        try:
            notifier.info("Starting similarity process...")
            notifier.info(
                f"Root folder: {self.image_folder}, "
                f"Threshold: {self.threshold}, "
                f"Hash resolution: {self.hash_size}, "
                f"Algo. K-d Tree: {self.use_kdtree_optimization}"
            )

            # Clear any previous summary page
            self.ui_frame.clear_summary()

            # Reset progress to 0% and show percentage
            self.ui_frame.update_progress(
                "Starting similarity process...", 0.0)

            # Reset statistics
            self._start_time = time.time()
            self._total_images_analyzed = 0
            self._total_duplicates_found = 0
            self._images_archived = 0
            self._archive_folders = {}  # Reset archive tracking

            # Update state
            self.state = 'analyzing'

            # Disable start button, enable stop button
            self.ui_frame.start_button.config(state='disabled')
            if hasattr(self.ui_frame, 'stop_button'):
                self.ui_frame.stop_button.config(state='normal')

            # Force UI update before starting analysis
            self.app_window.update_idletasks()

            # Start worker thread
            self._launch_analysis()

        except Exception as e:
            self.state = 'idle'  # Reset state on error
            self.ui_frame.start_button.config(state='normal')
            if hasattr(self.ui_frame, 'stop_button'):
                self.ui_frame.stop_button.config(state='disabled')
            notifier.error("An error occurred while starting the finding process",
                           exception=e
                           )

    def stop(self):
        """
        Stop the current process (analysis or review).

        Stops the background worker thread if it is running or stops
        the review process if it is in progress.
        """
        # Check process state
        if self.state == 'reviewing':
            # Stop review process
            self.review_stopped = True
            notifier.info("Stopping review...")

            # Force stop the review by triggering choice_var
            self.ui_frame.force_stop_review()
            return

        if self.state == 'analyzing':
            # Stop worker thread if running
            if self.analysis_worker and self.analysis_worker.is_alive():
                notifier.info("Stopping comparison worker...")
                self.analysis_worker.stop()
                self.ui_frame.update_progress_status(
                    "Stopping comparison...")
                self.state = 'stopping'
            return

        # Nothing is running
        notifier.debug(
            f"No active process to stop (state: {self.state})")

    def pause(self):
        """Pause Phase 1 analysis"""
        if self.analysis_worker and self.analysis_worker.is_alive():
            self.analysis_worker.pause()
            notifier.info("Analysis paused")

    def resume(self):
        """Resume Phase 1 analysis"""
        if self.analysis_worker and self.analysis_worker.is_alive():
            self.analysis_worker.resume()
            notifier.info("Analysis resumed")

    def go_to_previous_pair(self):
        """
        Go back to the previous image pair in review mode.

        This method restores the previous state, including:
        - Restoring archived images if they were archived
        - Moving the review index back by one
        - Re-displaying the previous pair
        """
        # Only available in review mode
        if self.state != 'reviewing':
            notifier.warning(
                "Previous functionality is only available during review")
            return

        # Check if there's history to go back to
        if len(self.review_history) < 1:
            notifier.info("Already at the first comparison")
            return

        # Pop the last action from history
        last_index, archived_image = self.review_history.pop()

        # Restore archived image if one was archived
        if archived_image:
            self._restore_image_from_archive(archived_image)

        # Move back the review index
        self.review_index = last_index

        # Re-display the previous pair
        self._display_next_pair()

    # ==================== PHASE 1: ANALYSIS ====================

    def _launch_analysis(self):
        """
        Launch background worker for Phase 1 analysis.

        REFACTORED ARCHITECTURE:
        1. Calculate all image hashes FIRST (at Controller level)
        2. Pass pre-computed hashes to Comparator worker thread
        3. Comparison runs in background (non-blocking UI)

        Benefits:
        - Persistent LRU cache for similarity scores
        - Hash processor shared across multiple analyses
        - Better separation of concerns
        """
        # Log algorithm choice
        # algorithm_name = "K-d Tree optimized (O(n log n))" if self.use_kdtree_optimization else "Classic (O(n²))"
        notifier.debug("Similarity Analysis (Phase 1) started...")

        # Step 1: Get all image paths
        image_paths = self._retrieve_image_file_paths()
        if not image_paths:
            notifier.warning("No images found in folder")
            self._conclude_process()
            return

        total_images = len(image_paths)
        self._total_images_analyzed = total_images
        notifier.info(f"Found {total_images} images to analyze")

        # Step 2: Calculate hashes (at Controller level for persistent caching)
        notifier.debug("Calculating images hashes...")
        # Show status WITHOUT percentage (blocking operation)
        self.ui_frame.update_progress_status(
            "Calculating image hashes...", show_percentage=False)

        # Force UI update before blocking hash calculation
        self.app_window.update_idletasks()

        # Measure hash calculation time
        hash_start_time = time.time()
        hashes = self.hash_processor.parallel_process_image_hashes(
            image_paths,
            self.hash_size
        )
        self._hash_calculation_time = time.time() - hash_start_time

        # Get cache statistics
        cache_stats = self.hash_processor.get_cache_info()
        self._cache_hits = cache_stats['hits']
        self._cache_misses = cache_stats['misses']
        self._cache_size = cache_stats['size']

        # Step 3: Create comparator worker with pre-computed hashes
        notifier.debug("Comparing images hashes...")
        self.analysis_worker = SimilarityAnalysisComparator(
            hashes=hashes,  # ← Pass pre-computed hashes
            threshold=self.threshold,
            progress_callback=self._handle_analysis_progress,
            completion_callback=self._on_analysis_complete,
            use_kdtree_optimization=self.use_kdtree_optimization
        )

        # Start the comparator thread
        self.analysis_worker.start()

    def _retrieve_image_file_paths(self):
        """
        Retrieves all image file paths from the folder recursively.

        Scans the root folder and all subdirectories for supported image formats.

        Returns:
            List[str]: List of image file paths (absolute paths).
        """
        try:
            image_paths = []
            for root, dirs, files in os.walk(self.image_folder):
                # Skip archive folders
                dirs[:] = [d for d in dirs if d != ARCHIVE_FOLDER_NAME]

                # Add all supported images from this directory
                for f in files:
                    if f.lower().endswith(SUPPORTED_IMAGE_FORMATS):
                        image_paths.append(os.path.join(root, f))

            return image_paths
        except Exception as e:
            notifier.error(
                f"Error retrieving image paths from {self.image_folder}",
                exception=e
            )
            return []

    def get_folder_stats(self):
        """
        Calculate statistics for the selected root folder.

        Returns:
            dict: Statistics containing:
                - subfolders_count: Number of subdirectories (excluding archive folders)
                - images_count: Total number of images found recursively
        """
        try:
            subfolders = set()
            images_count = 0

            for root, dirs, files in os.walk(self.image_folder):
                # Skip archive folders
                dirs[:] = [d for d in dirs if d != ARCHIVE_FOLDER_NAME]

                # Count subdirectories
                for d in dirs:
                    subfolders.add(os.path.join(root, d))

                # Count images
                for f in files:
                    if f.lower().endswith(SUPPORTED_IMAGE_FORMATS):
                        images_count += 1

            return {
                'subfolders_count': len(subfolders),
                'images_count': images_count
            }
        except Exception as e:
            notifier.error(
                f"Error calculating folder stats for {self.image_folder}",
                exception=e
            )
            return {
                'subfolders_count': 0,
                'images_count': 0
            }

    def _on_analysis_complete(self):
        """
        Callback when Phase 1 analysis completes.

        This method is called from the worker thread and uses app_window.after
        to safely update the UI from the main thread.
        """
        def complete_ui():
            # Guard clause: verify worker exists
            if not self.analysis_worker:
                notifier.error(
                    "Comparison completed but worker is None",
                    show_dialog=True
                )
                self.ui_frame.start_button.config(state='normal')
                if hasattr(self.ui_frame, 'stop_button'):
                    self.ui_frame.stop_button.config(state='disabled')
                return

            # Check for errors
            if self.analysis_worker.error:
                notifier.error(
                    f"An error occurred during analysis: {self.analysis_worker.error}",
                    show_dialog=True
                )
                self.ui_frame.start_button.config(state='normal')
                if hasattr(self.ui_frame, 'stop_button'):
                    self.ui_frame.stop_button.config(state='disabled')
                return

            # Get similar pairs found
            similar_pairs = self.analysis_worker.similar_pairs_found
            similar_pairs_count = len(similar_pairs)
            self._total_duplicates_found = similar_pairs_count

            # Get analysis time from worker
            self._analysis_time = self.analysis_worker.analysis_time

            # Log consolidated performance summary
            algorithm_name = (
                "K-d Tree O(n log n)"
                if self.use_kdtree_optimization
                else "Classic O(n²)"
            )
            total_time = self._hash_calculation_time + self._analysis_time
            theoretical_comparisons = (
                self._total_images_analyzed * (self._total_images_analyzed - 1)
            ) // 2

            # Format cache info
            cache_total = self._cache_hits + self._cache_misses
            if cache_total > 0:
                cache_hit_rate = (self._cache_hits / cache_total) * 100
                cache_info = (
                    f"Hash cache: {self._cache_hits}/{cache_total} hits "
                    f"({cache_hit_rate:.1f}% hit rate), "
                    f"cache size: {self._cache_size}"
                )
            else:
                cache_info = "Hash cache: N/A"

            notifier.debug(
                f"\n{'='*60}\n"
                f"PERFORMANCE SUMMARY\n"
                f"{'='*60}\n"
                f"Algorithm: {algorithm_name}\n"
                f"Total images: {self._total_images_analyzed}\n"
                f"Theoretical comparisons: {theoretical_comparisons:,}\n"
                f"{cache_info}\n"
                f"Phase 1 - Hash Calculation: {self._hash_calculation_time:.2f}s "
                f"({self._hash_calculation_time / total_time * 100:.1f}%)\n"
                f"Phase 2 - Analysis/Comparison: {self._analysis_time:.2f}s "
                f"({self._analysis_time / total_time * 100:.1f}%)\n"
                f"Total Time: {total_time:.2f}s\n"
                f"Duplicates Found: {similar_pairs_count}\n"
                f"{'='*60}"
            )

            if similar_pairs_count == 0:
                notifier.success("No duplicates found")
                self.ui_frame.update_progress_status(
                    "Analysis completed - No duplicates found", show_percentage=False
                )
                # Conclude the similarity process (Phase 1 only, no review needed)
                self._conclude_process()
                return

            # Show success notification with toast
            notifier.success(
                f"Analysis complete: {similar_pairs_count} duplicate(s) found",
                show_toast=True
            )

            # Start Phase 2: Interactive review
            notifier.debug("Similarity Review (Phase 2) started...")
            self._launch_review(similar_pairs)

        # Schedule UI update on main thread
        self.app_window.after(0, complete_ui)

    def _handle_analysis_progress(self, current: int, total: int):
        """
        Update UI with analysis progress.

        This method is called from the worker thread and uses app_window.after
        to safely update the UI from the main thread.

        Args:
            current: Current image being processed
            total: Total number of images
        """

        def update_ui():
            percentage = (current / total) * 100
            self.ui_frame.update_progress(
                f"Analysing image {current}/{total}",
                percentage
            )
            self.app_window.update_idletasks()

        # Schedule UI update on main thread
        self.app_window.after(0, update_ui)

    # ==================== PHASE 2: REVIEW ====================

    def _launch_review(self, similar_pairs):
        """
        Start Phase 2: Interactive review of similar pairs.

        Begins the interactive review process, allowing users to review
        and handle similar image pairs interactively.

        Args:
            similar_pairs: List of (img1, img2, similarity) tuples
        """
        # Update status
        self.ui_frame.update_progress(
            f"Interactive review: {len(similar_pairs)} duplicate(s) to process",
            0.0
        )

        # Store review state
        self.state = 'reviewing'  # Set state to reviewing
        self.review_index = 0
        self.similar_pairs = similar_pairs
        self.review_stopped = False
        self.review_history = []  # Reset history for new review session

        # Show first duplicate
        self._display_next_pair()

    def _display_next_pair(self):
        """
        Show next similar pair for user decision.

        Displays the next similar image pair in review mode (Phase 2: Review)
        for the user to review and handle interactively.
        """
        # Check if review was stopped
        if self.review_stopped:
            self._handle_review_stopped()
            return

        if self.review_index >= len(self.similar_pairs):
            # Review complete
            self._on_review_complete()
            return

        # Get current similar pair
        img1, img2, similarity = self.similar_pairs[self.review_index]
        current = self.review_index + 1
        total = len(self.similar_pairs)

        # Update progress
        percentage = (current / total) * 100
        self.ui_frame.update_progress(
            f"Reviewing similare {current}/{total}",
            percentage
        )

        # Show images and get user choice (pass root folder for relative path display)
        choice = self.ui_frame.show_images(
            img1, img2, similarity, root_folder=self.image_folder)

        # Track this step in history (for Previous functionality)
        self.review_history.append((self.review_index, choice))

        # Handle user choice
        if choice is None:
            # Skip - continue to next
            self.review_index += 1
            self._schedule_callback(100, self._display_next_pair)
        else:
            # Archive selected image
            self._move_image_to_archive(choice)
            self.review_index += 1
            self._schedule_callback(100, self._display_next_pair)

    def _on_review_complete(self):
        """
        Callback when all pairs have been reviewed.

        Completes the review process (Phase 2), cleans up review state,
        and concludes the entire similarity workflow.
        """
        notifier.info("Review complete - All duplicates processed")
        self.ui_frame.update_progress(
            "Review complete - All duplicates have been processed",
            100.0
        )

        # Clean up review state
        self.similar_pairs = None
        self.review_index = 0
        self.review_stopped = False

        # Conclude the entire similarity process (Phase 1 + Phase 2 complete)
        self._conclude_process()

    def _handle_review_stopped(self):
        """
        Handle early termination of review by user.

        Updates the UI and performs necessary cleanup when the review
        process is stopped by the user.
        """
        remaining = len(self.similar_pairs) - self.review_index
        notifier.info(
            f"Review stopped - {remaining} duplicate(s) not processed")
        self.ui_frame.update_progress_status(
            f"Review stopped - {remaining} duplicate(s) remaining"
        )

        # Clean up review state
        self.similar_pairs = None
        self.review_index = 0
        self.review_stopped = False

        # Conclude the similarity process (stopped early)
        self._conclude_process()

    # ==================== UTILITIES ====================

    def _move_image_to_archive(self, file_path: str):
        """
        Archive an image by moving it to the archive folder in its source directory.

        The archive folder is created in the same directory as the image (source folder),
        not in the root folder. This allows for organized archiving per folder.

        Args:
            file_path: Path to the image to archive
        """
        # Get the source folder (parent directory of the image)
        source_folder = os.path.dirname(file_path)

        # Create archive folder in the source folder
        archive_folder = os.path.join(source_folder, ARCHIVE_FOLDER_NAME)
        os.makedirs(archive_folder, exist_ok=True)

        try:
            archive_path = os.path.join(
                archive_folder,
                os.path.basename(file_path)
            )
            self.file_utils.move_file(file_path, archive_path)
            self._images_archived += 1  # Track archived images

            # Track archive folder for summary
            if archive_folder not in self._archive_folders:
                self._archive_folders[archive_folder] = 0
            self._archive_folders[archive_folder] += 1

            notifier.success(
                f"Image '{os.path.basename(file_path)}' moved to archive folder"
            )
        except Exception as e:
            notifier.error(
                f"Failed to archive '{os.path.basename(file_path)}'",
                exception=e
            )

    def _restore_image_from_archive(self, file_path: str):
        """
        Restore an archived image back to its source folder.

        This is used when the user goes back to a previous comparison
        and the image needs to be unarchived.

        Args:
            file_path: Original path of the image (in source folder, not archive)
        """
        # Get the source folder (parent directory of the original image)
        source_folder = os.path.dirname(file_path)

        # Construct archive path
        archive_folder = os.path.join(source_folder, ARCHIVE_FOLDER_NAME)
        archive_path = os.path.join(
            archive_folder,
            os.path.basename(file_path)
        )

        try:
            # Check if the archived file exists
            if not os.path.exists(archive_path):
                notifier.warning(
                    f"Archived image '{os.path.basename(file_path)}' not found in archive"
                )
                return

            # Move it back to the original location
            self.file_utils.move_file(archive_path, file_path)
            self._images_archived -= 1  # Decrement archived count

            # Update archive folder tracking
            if archive_folder in self._archive_folders:
                self._archive_folders[archive_folder] -= 1
                if self._archive_folders[archive_folder] <= 0:
                    del self._archive_folders[archive_folder]

            notifier.success(
                f"Image '{os.path.basename(file_path)}' restored from archive"
            )
        except Exception as e:
            notifier.error(
                f"Failed to restore '{os.path.basename(file_path)}' from archive",
                exception=e
            )

    def _conclude_process(self):
        """
        Conclude the entire similarity workflow.

        Finalizes the similarity process (Phase 1 only or Phase 1 + 2)
        and updates the UI to reflect completion. This is the central exit point
        for the similarity workflow.
        """
        notifier.success("Similarity search completed !!!")
        self.ui_frame.update_progress_status(
            "Similarity search completed !!!", show_percentage=False)

        # Calculate total time
        total_time = time.time() - self._start_time

        # Prepare statistics for summary page
        algorithm_name = (
            "K-d Tree O(n log n)"
            if self.use_kdtree_optimization
            else "Classic O(n²)"
        )

        stats = {
            'total_images': self._total_images_analyzed,
            'duplicates_found': self._total_duplicates_found,
            'images_archived': self._images_archived,
            'hash_time': self._hash_calculation_time,
            'analysis_time': self._analysis_time,
            'total_time': total_time,
            'algorithm': algorithm_name,
            # Dict {folder_path: count}
            'archive_folders': self._archive_folders,
            'root_folder': self.image_folder  # Root folder for relative path calculation
        }

        # Display summary page
        self.ui_frame.show_summary(stats)

        # Reset process state
        self.state = 'idle'

        # Re-enable UI buttons
        self.ui_frame.start_button.config(state='normal')
        if hasattr(self.ui_frame, 'stop_button'):
            self.ui_frame.stop_button.config(state='disabled')
