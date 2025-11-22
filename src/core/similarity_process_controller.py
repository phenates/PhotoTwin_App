#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Similarity Process Controller for PhotoTwin Application

This module provides the SimilarityProcessController class that orchestrates
the entire similarity detection workflow, managing the transition between
analysis and interactive review phases.
"""

import os
from typing import Optional

from src.config.constants import ARCHIVE_FOLDER_NAME
from src.core.image_similarity_worker import ImageSimilarityWorker
from src.utils.app_notifier import notifier
from src.utils.file_utils import FileUtils


class SimilarityProcessController:
    """
    Controls the entire similarity workflow (Phase 1: Analysis + Phase 2: Review).

    This controller orchestrates the similarity detection process, managing
    the transition between analysis and interactive review phases.

    Attributes:
        app_window: Main application window (for UI callbacks)
        ui_manager: UI manager for displaying images and updates
        image_folder: Path to folder containing images
        threshold: Similarity threshold percentage
        hash_size: Hash resolution size

        # Phase 1 state
        analysis_worker: Background worker thread

        # Phase 2 state
        similar_pairs: List of (img1, img2, similarity) tuples
        review_index: Current review position
        review_stopped: Flag for early termination

        # Process state
        state: 'idle' | 'analyzing' | 'reviewing'
    """

    def __init__(self, app_window, ui_manager, image_folder: str,
                 threshold: float, hash_size: int, file_utils: FileUtils,
                 use_lsh_optimization: bool = False):
        """
        Initialize the similarity process controller.

        Args:
            app_window: Main application window
            ui_manager: UI manager instance
            image_folder: Path to folder containing images
            threshold: Similarity threshold percentage (0-100)
            hash_size: Hash resolution size (typically 8 or 16)
            file_utils: File utilities instance
            use_lsh_optimization: If True, use LSH optimization (O(n) instead of O(n²))
        """
        # Dependencies
        self.app_window = app_window
        self.ui_manager = ui_manager
        self.image_folder = image_folder
        self.threshold = threshold
        self.hash_size = hash_size
        self.file_utils = file_utils
        self.use_lsh_optimization = use_lsh_optimization

        # State
        self.state = 'idle'
        self.analysis_worker: Optional[ImageSimilarityWorker] = None

        # Phase 2 review state
        self.similar_pairs = None
        self.review_index = 0
        self.review_stopped = False

    # ==================== PUBLIC API ====================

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
            self.ui_manager.update_progress_status(
                "Starting similarity process...")

            # Update state
            self.state = 'analyzing'

            # Disable start button, enable stop button
            self.ui_manager.start_button.config(state='disabled')
            if hasattr(self.ui_manager, 'stop_button'):
                self.ui_manager.stop_button.config(state='normal')

            # Start worker thread
            self._launch_analysis()

        except Exception as e:
            self.state = 'idle'  # Reset state on error
            self.ui_manager.start_button.config(state='normal')
            if hasattr(self.ui_manager, 'stop_button'):
                self.ui_manager.stop_button.config(state='disabled')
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
            self.ui_manager.force_stop_review()
            return

        if self.state == 'analyzing':
            # Stop worker thread if running
            if self.analysis_worker and self.analysis_worker.is_alive():
                notifier.info("Stopping comparison worker...")
                self.analysis_worker.stop()
                self.ui_manager.update_progress_status(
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

    # ==================== PHASE 1: ANALYSIS ====================

    def _launch_analysis(self):
        """
        Launch background worker for Phase 1 analysis.

        Creates and starts an ImageSimilarityWorker thread to perform
        the image similarity analysis in the background.
        """
        # Log algorithm choice
        algorithm_name = "LSH-optimized (O(n))" if self.use_lsh_optimization else "Classic (O(n²))"
        notifier.info(f"Starting analysis with {algorithm_name} algorithm")

        # Create worker with callbacks (Phase 1: Non-blocking analysis)
        self.analysis_worker = ImageSimilarityWorker(
            image_folder=self.image_folder,
            threshold=self.threshold,
            hash_size=self.hash_size,
            progress_callback=self._handle_analysis_progress,
            similar_pair_callback=None,  # No blocking callback in Phase 1
            completion_callback=self._on_analysis_complete,
            use_lsh_optimization=self.use_lsh_optimization
        )

        # Start the worker thread
        self.analysis_worker.start()
        notifier.debug(f"Background analysis worker started (Phase 1) with {algorithm_name}")

    def _on_analysis_complete(self):
        """
        Callback when Phase 1 analysis completes.

        This method is called from the worker thread and uses app_window.after
        to safely update the UI from the main thread.
        """
        def complete_ui():
            notifier.debug(
                "_on_analysis_complete: complete_ui called")

            # Guard clause: verify worker exists
            if not self.analysis_worker:
                notifier.error(
                    "Comparison completed but worker is None",
                    show_dialog=True
                )
                self.ui_manager.start_button.config(state='normal')
                if hasattr(self.ui_manager, 'stop_button'):
                    self.ui_manager.stop_button.config(state='disabled')
                return

            # Check for errors
            if self.analysis_worker.error:
                notifier.error(
                    f"An error occurred during analysis: {self.analysis_worker.error}",
                    show_dialog=True
                )
                self.ui_manager.start_button.config(state='normal')
                if hasattr(self.ui_manager, 'stop_button'):
                    self.ui_manager.stop_button.config(state='disabled')
                return

            # Get similar pairs found
            similar_pairs = self.analysis_worker.similar_pairs_found
            similar_pairs_count = len(similar_pairs)
            notifier.debug(f"Similar pairs found: {similar_pairs_count}")

            if similar_pairs_count == 0:
                notifier.success("No duplicates found")
                self.ui_manager.update_progress_status(
                    "Search completed - No duplicates found"
                )
                # Conclude the similarity process (Phase 1 only, no review needed)
                self._conclude_process()
                return

            # Show success notification with toast
            notifier.debug(
                f"About to show toast notification for {similar_pairs_count} duplicates")
            notifier.success(
                f"Analysis complete: {similar_pairs_count} duplicate(s) found",
                show_toast=True
            )

            # Start Phase 2: Interactive review
            notifier.debug("Starting Phase 2: Interactive review")
            self._launch_review(similar_pairs)
            notifier.debug("Phase 2 started")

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
        notifier.debug("_handle_analysis_progress")

        def update_ui():
            percentage = (current / total) * 100
            self.ui_manager.update_progress(
                f"Processing image {current}/{total}",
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
        notifier.debug(
            f"_launch_review called with {len(similar_pairs)} similar pairs")

        # Update status
        self.ui_manager.update_progress(
            f"Interactive review: {len(similar_pairs)} duplicate(s) to process",
            0.0
        )
        notifier.debug("Status updated")

        # Store review state
        self.state = 'reviewing'  # Set state to reviewing
        self.review_index = 0
        self.similar_pairs = similar_pairs
        self.review_stopped = False
        notifier.debug("Review state initialized")

        # Show first duplicate
        notifier.debug("About to show first duplicate")
        self._display_next_pair()
        notifier.debug("_display_next_pair called")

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
        self.ui_manager.update_progress(
            f"Reviewing duplicate {current}/{total}",
            percentage
        )

        # Show images and get user choice
        choice = self.ui_manager.show_images(img1, img2, similarity)

        # Handle user choice
        if choice is None:
            # Skip - continue to next
            self.review_index += 1
            self.app_window.after(100, self._display_next_pair)
        else:
            # Archive selected image
            self._move_image_to_archive(choice)
            self.review_index += 1
            self.app_window.after(100, self._display_next_pair)

    def _on_review_complete(self):
        """
        Callback when all pairs have been reviewed.

        Completes the review process (Phase 2), cleans up review state,
        and concludes the entire similarity workflow.
        """
        notifier.success("Review complete - All duplicates processed")
        self.ui_manager.update_progress(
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
        self.ui_manager.update_progress_status(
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
        Archive an image by moving it to the archive folder.

        Args:
            file_path: Path to the image to archive
        """
        archive_folder = os.path.join(self.image_folder, ARCHIVE_FOLDER_NAME)
        os.makedirs(archive_folder, exist_ok=True)

        try:
            archive_path = os.path.join(
                archive_folder,
                os.path.basename(file_path)
            )
            self.file_utils.move_file(file_path, archive_path)
            notifier.success(
                f"Image '{os.path.basename(file_path)}' moved to archive folder"
            )
        except Exception as e:
            notifier.error(
                f"Failed to archive '{os.path.basename(file_path)}'",
                exception=e
            )

    def _conclude_process(self):
        """
        Conclude the entire similarity workflow.

        Finalizes the similarity process (Phase 1 only or Phase 1 + 2)
        and updates the UI to reflect completion. This is the central exit point
        for the similarity workflow.

        Future enhancement: Could show a summary page with statistics:
        - Total images analyzed
        - Similar pairs found
        - Images archived
        - Processing time
        """
        notifier.success("Similarity search completed")
        self.ui_manager.update_progress_status("Similarity search completed.")

        # Reset process state
        self.state = 'idle'

        # Re-enable UI buttons
        self.ui_manager.start_button.config(state='normal')
        if hasattr(self.ui_manager, 'stop_button'):
            self.ui_manager.stop_button.config(state='disabled')
