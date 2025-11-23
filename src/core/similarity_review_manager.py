#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Similarity Review Manager for PhotoTwin Application

Manages interactive review of similar image pairs (Phase 2).
Separated from SimilarityProcessController for better separation of concerns.
"""

import os
from typing import Callable, List, Optional, Tuple

from src.config.constants import ARCHIVE_FOLDER_NAME
from src.utils.app_notifier import notifier
from src.utils.file_utils import FileUtils


class SimilarityReviewManager:
    """
    Manages interactive review of similar image pairs.

    This manager handles Phase 2 of the similarity workflow:
    - Display similar pairs one by one
    - Wait for user decision (archive left, archive right, skip)
    - Handle early termination
    - Track review progress

    Attributes:
        similar_pairs: List of (img1, img2, similarity) tuples to review
        review_index: Current position in review
        review_stopped: Flag for early termination
        app_window: Main application window (for UI callbacks)
        ui_manager: UI manager for displaying images
        image_folder: Path to folder containing images
        file_utils: File utilities instance
    """

    def __init__(
        self,
        app_window,
        ui_manager,
        image_folder: str,
        file_utils: FileUtils,
        similar_pairs: List[Tuple[str, str, float]]
    ):
        """
        Initialize the similarity review manager.

        Args:
            app_window: Main application window
            ui_manager: UI manager instance
            image_folder: Path to folder containing images
            file_utils: File utilities instance
            similar_pairs: List of (img1, img2, similarity) tuples to review
        """
        self.app_window = app_window
        self.ui_manager = ui_manager
        self.image_folder = image_folder
        self.file_utils = file_utils
        self.similar_pairs = similar_pairs

        # Review state
        self.review_index = 0
        self.review_stopped = False

        # Callbacks
        self.completion_callback: Optional[Callable[[], None]] = None

    def start_review(self, completion_callback: Optional[Callable[[], None]] = None):
        """
        Start the interactive review process.

        Args:
            completion_callback: Called when review completes (all pairs reviewed or stopped)
        """
        self.completion_callback = completion_callback
        self.review_index = 0
        self.review_stopped = False

        notifier.info(f"Starting review of {len(self.similar_pairs)} similar pair(s)")

        # Update UI status
        self.ui_manager.update_progress(
            f"Interactive review: {len(self.similar_pairs)} duplicate(s) to process",
            0.0
        )

        # Show first duplicate
        self._display_next_pair()

    def stop(self):
        """
        Stop the review process early.

        This is called when user clicks Stop during review.
        """
        self.review_stopped = True
        notifier.info("Stopping review...")

        # Force stop the review by triggering choice_var
        self.ui_manager.force_stop_review()

    def _display_next_pair(self):
        """
        Display the next similar pair for user decision.

        This is the core review loop:
        1. Check if review was stopped
        2. Check if all pairs have been reviewed
        3. Display current pair and wait for user decision
        4. Handle user choice (archive or skip)
        5. Move to next pair
        """
        # Check if review was stopped
        if self.review_stopped:
            self._handle_review_stopped()
            return

        # Check if all pairs have been reviewed
        if self.review_index >= len(self.similar_pairs):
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

        # Show images and get user choice (BLOCKING call - waits for user)
        choice = self.ui_manager.show_images(img1, img2, similarity)

        # Handle user choice
        if choice is None:
            # Skip - continue to next
            self.review_index += 1
            self.app_window.after(100, self._display_next_pair)
        else:
            # Archive selected image
            self._archive_image(choice)
            self.review_index += 1
            self.app_window.after(100, self._display_next_pair)

    def _archive_image(self, file_path: str):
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

    def _on_review_complete(self):
        """
        Called when all pairs have been reviewed.

        Cleans up review state and calls completion callback.
        """
        notifier.success("Review complete - All duplicates processed")
        self.ui_manager.update_progress(
            "Review complete - All duplicates have been processed",
            100.0
        )

        # Clean up review state
        self.review_index = 0
        self.review_stopped = False

        # Call completion callback if provided
        if self.completion_callback:
            self.completion_callback()

    def _handle_review_stopped(self):
        """
        Handle early termination of review by user.

        Updates UI and performs necessary cleanup.
        """
        remaining = len(self.similar_pairs) - self.review_index
        notifier.info(
            f"Review stopped - {remaining} duplicate(s) not processed"
        )
        self.ui_manager.update_progress_status(
            f"Review stopped - {remaining} duplicate(s) remaining"
        )

        # Clean up review state
        self.review_index = 0
        self.review_stopped = False

        # Call completion callback if provided
        if self.completion_callback:
            self.completion_callback()

    def get_review_progress(self) -> Tuple[int, int]:
        """
        Get current review progress.

        Returns:
            Tuple of (current_index, total_pairs)
        """
        return (self.review_index, len(self.similar_pairs))

    def is_review_complete(self) -> bool:
        """
        Check if review is complete.

        Returns:
            True if all pairs have been reviewed, False otherwise
        """
        return self.review_index >= len(self.similar_pairs)

    def is_review_stopped(self) -> bool:
        """
        Check if review was stopped early.

        Returns:
            True if review was stopped, False otherwise
        """
        return self.review_stopped
