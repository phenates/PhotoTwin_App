#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PhotoTwinApp v1.0

PhotoTwinApp is a user-friendly application designed to help users identify and manage similar images within a given folder.
By utilizing image hashes to compare files, the application detects duplicate or highly similar images and moves them to a dedicated archive folder.

Key Features:
- Graphical Interface: Easily select the image folder through an intuitive interface.
- Similarity Detection: Utilizes image hashes and a similarity score to compare images.
- Visualization and Choice: Displays similar images side by side for informed decision-making.
- Automated Archiving: Moves selected images to an archive folder for better organization.
- Customization: Adjust the similarity threshold according to your needs.

@author: phenates
License: [License type, if applicable]
"""

import importlib
import os
import sys
from tkinter import PhotoImage
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox

from src.config.constants import (
    VERSION,
    APP_NAME,
    REQUIRED_LIBRARIES,
    SUPPORTED_IMAGE_FORMATS,
    ARCHIVE_FOLDER_NAME
)
from src.config.settings_manager import SettingsManager
from src.core.image_hash_processor import ImageHashProcessor
from src.core.image_similarity_worker import ImageSimilarityWorker
from src.utils.file_utils import FileUtils
from src.utils.app_notifier import notifier
from src.ui.app_window_manager import UIManager


class PhotoTwinApp:
    """
    Main class for the PhotoTwinApp application.

    Attributes:
        app_window (Tk): The main window of the application.
        threshold (float): The similarity threshold for detecting similar images, in percentage.
        hash_size (int): The size for resizing images before hashing.
        required_libraries (dict): The libraries required for the application.
        image_folder (str): The path to the folder containing images.
        image_hashes (dict): A dictionary to store image hashes.
        similarity_analysis_worker (ImageSimilarityWorker): Background worker thread for Phase 1 analysis.
        is_processing (bool): Flag to track if analysis is currently running.
    """

    def __init__(self, app_window):
        """
        Initializes the application with default settings and sets up the user interface.

        Initialization sequence:
        1. Store app_window window reference
        2. Load user preferences (single loading point)
        3. Configure window (title, theme, geometry, icon)
        4. Initialize application state (attributes from preferences and constants)
        5. Check required libraries
        6. Initialize core components (UI, image processor, file utils)
        7. Setup worker thread placeholders
        8. Build user interface
        9. Connect notifier and event handlers

        Args:
            app_window (Tk): The main window of the application.
        """

        # WINDOW REFERENCE
        self.app_window = app_window

        # LOAD USER PREFERENCES (single loading point)
        self.settings = SettingsManager.load()

        # INITIALIZE APPLICATION STATE
        # From preferences
        self.threshold = self.settings.threshold
        self.hash_size = self.settings.hash_size
        self.image_folder = self.settings.last_folder

        # From constants
        self.required_libraries = REQUIRED_LIBRARIES

        # Runtime state
        self.image_hashes = {}

        # CONFIGURE WINDOW (title, theme, size, position, icon)
        self._configure_app_window()

        # CHECK DEPENDENCIES
        self.verify_required_libraries()

        # INITIALIZE CORE COMPONENTS
        self.ui_manager = UIManager(self.app_window, self, self.settings)
        self.image_hash_processor = ImageHashProcessor()
        self.file_utils = FileUtils()

        # SETUP WORKER THREAD (placeholders)
        self.similarity_analysis_worker = None
        self.is_processing = False

        # PROCESS STATE TRACKING
        # Possible states: 'idle', 'comparing', 'review', 'stopping'
        self.process_state = 'idle'

        # BUILD USER INTERFACE
        self.ui_manager.setup_app_window_manager()

        # CONNECT NOTIFIER AND EVENT HANDLERS
        # Connect notifier to UI log widget for live logging
        notifier.set_ui_widget(self.ui_manager.log_text, self.app_window)

        # Register cleanup handler for window close event
        self.app_window.protocol(
            "WM_DELETE_WINDOW", self.on_app_window_closing)

        notifier.success("message", False, True)

    def _configure_app_window(self):
        """
        Configures the main application window with user preferences.

        This method sets the window title, theme, size, and position based on saved preferences,
        and applies the application icon.
        """
        # Set title
        self.app_window.title(f"{APP_NAME} {VERSION}")

        # Apply theme
        try:
            self.app_window.style.theme_use(self.settings.theme)
            notifier.debug(f"Applied theme: {self.settings.theme}")
        except Exception as e:
            notifier.warning(
                f"Failed to apply theme '{self.settings.theme}', using default. {e}", True)

        # Set window size
        if self.settings.window_size:
            width, height = self.settings.window_size
            notifier.debug(f"Setting window size: {width}x{height}")
        else:
            width, height = 1200, 800  # Default size
            notifier.debug("Using default window size: 1200x800")

        # Set window position
        if self.settings.window_position:
            x, y = self.settings.window_position
            geometry_str = f"{width}x{height}+{x}+{y}"
            notifier.debug(f"Setting window geometry: {geometry_str}")
        else:
            geometry_str = f"{width}x{height}"
            notifier.debug(
                f"Setting window size (centered by system): {geometry_str}")

        self.app_window.geometry(geometry_str)

        # Set application window icon.
        """
        For development: tries to load icon from assets folder.
        For PyInstaller packages: uses the embedded icon from the executable.
        """
        try:
            # For Windows .exe package, use icon embedded by PyInstaller
            if getattr(sys, 'frozen', False):
                self.app_window.iconbitmap(sys.executable)
                notifier.debug(
                    "Loaded window icon from PyInstaller executable")
            else:
                # Development mode: load icon from assets
                icon_path = "assets/icons/icon-32.png"
                if os.path.exists(icon_path):
                    icon = PhotoImage(file=icon_path)
                    self.app_window.iconphoto(True, icon)
                    notifier.debug(f"Loaded window icon from {icon_path}")
                else:
                    notifier.debug("No icon file found, using default")
        except Exception as e:
            notifier.warning("Failed to set window icon", exception=e)

        # Make window resizable
        self.app_window.resizable(True, True)

    def on_app_window_closing(self):
        """
        Perform cleanup operations and save preferences when the window is closed.
        """
        try:
            notifier.info("Cleaning up resources...")

            # Stop worker thread if running
            if self.similarity_analysis_worker and self.similarity_analysis_worker.is_alive():
                notifier.info("Stopping comparison worker...")
                self.similarity_analysis_worker.stop()
                self.similarity_analysis_worker.join(timeout=2.0)

            # Save user preferences
            try:
                # Update preferences with current values
                self.settings.last_folder = self.image_folder if self.image_folder else ""
                notifier.debug(
                    f"Settings, saving last_folder: {self.settings.last_folder}")
                self.settings.threshold = float(
                    self.ui_manager.threshold_entry.get())
                self.settings.hash_size = int(
                    self.ui_manager.hash_size_entry.get())
                notifier.debug(
                    f"Settings, saving similarity parameters: threshold={self.settings.threshold}, hash_size={self.settings.hash_size}")

                # Save window size and position
                self.settings.window_size = (
                    self.app_window.winfo_width(), self.app_window.winfo_height())
                self.settings.window_position = (
                    self.app_window.winfo_x(), self.app_window.winfo_y())
                notifier.debug(
                    f"Settings, saving window geometry: size={self.settings.window_size}, position={self.settings.window_position}")

                # Save current theme
                self.settings.theme = self.ui_manager.current_theme
                notifier.debug(
                    f"Settings, saving app theme: {self.settings.theme}")

                # Validate and save
                self.settings.validate()
                self.settings.save()

            except Exception as e:
                notifier.error("Error saving preferences", exception=e)

            self.image_hashes.clear()
        except Exception as e:
            notifier.error("Error during cleanup", exception=e)
        finally:
            notifier.info(f"{APP_NAME}-{VERSION} closed...\n")
            self.app_window.destroy()

    def verify_required_libraries(self):
        """
        Verifies that all required libraries are installed.

        This method checks if all necessary libraries are installed and raises an error
        if any libraries are missing, providing instructions on how to install them.
        """
        missing_libraries = []
        for library, package in self.required_libraries.items():
            if library not in ["os", "sys", "shutil", "subprocess", "multiprocessing"]:
                try:
                    importlib.import_module(library)
                except ImportError:
                    missing_libraries.append(package)

        if missing_libraries:
            notifier.error(
                f"The following libraries are missing: {', '.join(missing_libraries)}\n"
                f"To install them, run the following command:\n"
                f"pip install {' '.join(missing_libraries)}",
                "Missing Libraries", show_dialog=True
            )
            sys.exit(1)

    def start_similarity_process(self):
        """
        Initiates the similarity search process using a background thread.

        This method starts the similarity search process by validating inputs,
        configuring the UI, and starting a background worker thread to perform
        the similarity search without blocking the main UI.
        """
        # Prevent starting if already processing
        if self.is_processing:
            notifier.warning("Image comparison is already in progress.",
                             show_dialog=True
                             )
            return

        try:
            # Validate inputs
            if not self._check_user_inputs():
                return

            notifier.info("Starting similarity process...")
            self.ui_manager.update_progress_status(
                "Starting similarity process...")
            self.image_hashes = {}
            self.is_processing = True
            self.process_state = 'comparing'  # Set state to comparing

            # Disable start button, enable stop button
            self.ui_manager.start_button.config(state='disabled')
            if hasattr(self.ui_manager, 'stop_button'):
                self.ui_manager.stop_button.config(state='normal')

            # Start worker thread
            self.launch_similarity_analysis_worker()

        except Exception as e:
            self.is_processing = False
            self.process_state = 'idle'  # Reset state on error
            self.ui_manager.start_button.config(state='normal')
            if hasattr(self.ui_manager, 'stop_button'):
                self.ui_manager.stop_button.config(state='disabled')
            notifier.error("An error occurred while starting the finding process",
                           exception=e
                           )

    def launch_similarity_analysis_worker(self):
        """
        Launches a background worker thread to analyze and process duplicate images.

        This method creates and starts an ImageSimilarityWorker thread to perform
        the image similarity analysis in the background, ensuring the UI remains responsive.
        """
        # Create worker with callbacks (Phase 1: Non-blocking analysis)
        self.similarity_analysis_worker = ImageSimilarityWorker(
            image_folder=self.image_folder,
            threshold=self.threshold,
            hash_size=self.hash_size,
            progress_callback=self._handle_progress_update,
            similar_pair_callback=None,  # No blocking callback in Phase 1
            completion_callback=self._on_similarity_analysis_complete
        )

        # Start the worker thread
        self.similarity_analysis_worker.start()
        self.is_processing = True
        notifier.debug("Background analysis worker started (Phase 1)")

    def _check_user_inputs(self):
        """
        Validates user inputs for threshold and hash size.

        This method ensures that the user inputs for threshold and hash size are valid
        and returns True if the inputs are valid, otherwise False.
        """
        try:
            self.threshold = float(self.ui_manager.threshold_entry.get())
            self.hash_size = int(self.ui_manager.hash_size_entry.get())
            return True
        except ValueError:
            notifier.error(
                "Invalid Input: Please enter valid numbers for the threshold and hash size.",
                show_dialog=True
            )
            return False

    def _retrieve_image_file_paths(self):
        """
        Retrieves all image file paths from the selected folder.

        Returns:
            list: List of image paths, or None if an error occurred
        """
        try:
            return [
                os.path.join(self.image_folder, f)
                for f in os.listdir(self.image_folder)
                if f.lower().endswith(SUPPORTED_IMAGE_FORMATS)
            ]
        except Exception as e:
            notifier.error(
                "Error: Failed to retrieve image paths", exception=e)
            return None

    # def _initialize_progress(self, total_images):
    #     """
    #     Initializes the progress bar for the comparison process.

    #     Args:
    #         total_images (int): Total number of images to process
    #     """
    #     self.ui_manager.progress_bar.config(mode='determinate', maximum=total_images)
    #     self.ui_manager.progress_bar.stop()
    #     self.ui_manager.progress_bar['value'] = 0

    # def _calculate_hashes(self, image_paths):
    #     """
    #     Calculates hashes for all images in parallel.

    #     Args:
    #         image_paths (list): List of image paths

    #     Returns:
    #         dict: Dictionary mapping image paths to their hashes
    #     """
    #     self.image_hashes = self.image_hash_processor.parallel_process_image_hashes(
    #         image_paths,
    #         self.hash_size
    #     )
    #     return self.image_hashes

    # def _compare_and_process_duplicates(self, image_paths, hashes):
    #     """
    #     Compares images and processes duplicates.

    #     Args:
    #         image_paths (list): List of image paths
    #         hashes (dict): Dictionary of image hashes
    #     """
    #     compared_pairs = set()
    #     total_images = len(image_paths)

    #     for i, filename in enumerate(image_paths):
    #         if not filename.lower().endswith(SUPPORTED_IMAGE_FORMATS):
    #             continue

    #         image_hash = hashes.get(filename)
    #         if image_hash is None:
    #             continue

    #         duplicate_found = self._find_and_handle_duplicate(
    #             filename,
    #             image_hash,
    #             image_paths,
    #             hashes,
    #             compared_pairs,
    #             i
    #         )

    #         if not duplicate_found:
    #             self.image_hashes[filename] = image_hash

    #         self._refresh_progress_display(i + 1, total_images)

    # def _find_and_handle_duplicate(self, filename, image_hash, image_paths,
    #                                hashes, compared_pairs, current_index):
    #     """
    #     Finds and handles a duplicate for the given image.

    #     Args:
    #         filename (str): Current image filename
    #         image_hash: Hash of the current image
    #         image_paths (list): All image paths
    #         hashes (dict): All image hashes
    #         compared_pairs (set): Set of already compared pairs
    #         current_index (int): Index of current image

    #     Returns:
    #         bool: True if duplicate was found and handled, False otherwise
    #     """
    #     for j, existing_filename in enumerate(image_paths):
    #         if j <= current_index:
    #             continue

    #         if (filename, existing_filename) in compared_pairs or \
    #            (existing_filename, filename) in compared_pairs:
    #             continue

    #         compared_pairs.add((filename, existing_filename))
    #         existing_hash = hashes.get(existing_filename)

    #         similarity_score = self.image_hash_processor.determine_similarity_score(
    #             image_hash,
    #             existing_hash
    #         )

    #         notifier.info(
    #             f"Comparing {filename} with {existing_filename}: "
    #             f"Similarity Score = {similarity_score:.2f}%"
    #         )

    #         if similarity_score >= self.threshold:
    #             if self._handle_duplicate_pair(filename, existing_filename, similarity_score):
    #                 return True
    #             else:
    #                 return False  # User skipped

    #     return False

    # def _handle_duplicate_pair(self, image1, image2, similarity_score):
    #     """
    #     Handles a detected duplicate pair by showing images and archiving selected one.

    #     Args:
    #         image1 (str): Path to first image
    #         image2 (str): Path to second image
    #         similarity_score (float): Similarity percentage

    #     Returns:
    #         bool: True if image was archived, False if user skipped
    #     """
    #     choice = self.ui_manager.show_images(image1, image2, similarity_score)

    #     if choice is None:
    #         self.ui_manager.status_label.config(
    #             text="Operation skipped. No files will be moved."
    #         )
    #         return False

    #     self._move_image_to_archive(choice)
    #     return True

    def _move_image_to_archive(self, file_path):
        """
        Archives an image by moving it to the archive folder.

        Args:
            file_path (str): Path to the image to archive
        """
        archive_folder = os.path.join(self.image_folder, ARCHIVE_FOLDER_NAME)
        os.makedirs(archive_folder, exist_ok=True)

        try:
            archive_path = os.path.join(
                archive_folder,
                os.path.basename(file_path)
            )
            notifier.success(
                f"Moving similar image to {ARCHIVE_FOLDER_NAME}: "
                f"{os.path.basename(file_path)}"
            )
            self.file_utils.move_file(file_path, archive_path)
        except Exception as e:
            notifier.info(
                f"Error moving file {os.path.basename(file_path)} "
                f"to {ARCHIVE_FOLDER_NAME}: {e}"
            )

    def _refresh_progress_display(self, current, total):
        """
        Updates the progress bar and status label.

        Args:
            current (int): Current progress count
            total (int): Total number of images
        """
        notifier.debug("_refresh_progress_display")
        percentage = (current / total) * 100
        self.ui_manager.update_progress(
            f"Processing image {current}/{total}",
            percentage
        )
        self.app_window.update_idletasks()

    def _handle_progress_update(self, current: int, total: int):
        """
        Callback for progress updates from worker thread.

        This method is called from the worker thread and uses app_window.after
        to safely update the UI from the main thread.

        Args:
            current: Current progress count
            total: Total number of images
        """
        notifier.debug("_handle_progress_update")

        def update_ui():
            self._refresh_progress_display(current, total)

        # Schedule UI update on main thread
        self.app_window.after(0, update_ui)

    def _on_duplicate_found(self, image1: str, image2: str, similarity: float) -> bool:
        """
        Callback when a duplicate pair is found by the worker thread.

        This method is called from the worker thread and uses app_window.after
        to safely interact with the UI from the main thread.

        Args:
            image1: Path to first image
            image2: Path to second image
            similarity: Similarity percentage

        Returns:
            True to continue processing, False to stop
        """
        # Use a list to store the result (mutable container for closure)
        result = [None]

        def show_images_ui():
            """Show images and get user choice (runs on main thread)"""
            choice = self.ui_manager.show_images(image1, image2, similarity)

            if choice is None:
                # User skipped - continue to next pair
                self.ui_manager.update_progress_status(
                    "Operation skipped. Continuing to next pair..."
                )
                notifier.info("Operation skipped. Continuing to next pair...")
                result[0] = True  # Continue processing (skip to next)
            else:
                self._move_image_to_archive(choice)
                result[0] = True  # Continue processing

        # Schedule UI interaction on main thread and wait for completion
        self.app_window.after(0, show_images_ui)

        # Wait for UI interaction to complete (with timeout)
        import time
        timeout = 60.0  # 60 seconds timeout
        start_time = time.time()
        while result[0] is None and (time.time() - start_time) < timeout:
            # Check if worker was stopped
            if self.similarity_analysis_worker and self.similarity_analysis_worker.is_stopped():
                notifier.warning("Worker stopped during duplicate handling")
                return False  # Stop processing
            time.sleep(0.1)

        return result[0] if result[0] is not None else False

    def _on_similarity_analysis_complete(self):
        """
        Callback when the comparison worker completes.

        This method is called from the worker thread and uses app_window.after
        to safely update the UI from the main thread.
        """
        def complete_ui():
            self.is_processing = False
            notifier.debug(
                "_on_similarity_analysis_complete: complete_ui called")

            # Guard clause: verify worker exists
            if not self.similarity_analysis_worker:
                notifier.error(
                    "Comparison completed but worker is None",
                    show_dialog=True
                )
                self.ui_manager.start_button.config(state='normal')
                if hasattr(self.ui_manager, 'stop_button'):
                    self.ui_manager.stop_button.config(state='disabled')
                return

            # Check for errors
            if self.similarity_analysis_worker.error:
                notifier.error(
                    f"An error occurred during analysis: {self.similarity_analysis_worker.error}",
                    show_dialog=True
                )
                self.ui_manager.start_button.config(state='normal')
                if hasattr(self.ui_manager, 'stop_button'):
                    self.ui_manager.stop_button.config(state='disabled')
                return

            # Get similar pairs found
            similar_pairs = self.similarity_analysis_worker.similar_pairs_found
            similar_pairs_count = len(similar_pairs)
            notifier.debug(f"Similar pairs found: {similar_pairs_count}")

            if similar_pairs_count == 0:
                notifier.success("No duplicates found")
                self.ui_manager.update_progress_status(
                    "Search completed - No duplicates found"
                )
                self.ui_manager.start_button.config(state='normal')
                if hasattr(self.ui_manager, 'stop_button'):
                    self.ui_manager.stop_button.config(state='disabled')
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
            self._start_interactive_review(similar_pairs)
            notifier.debug("Phase 2 started")

        # Schedule UI update on main thread
        self.app_window.after(0, complete_ui)

    def _start_interactive_review(self, similar_pairs):
        """
        Begins the interactive review of similar image pairs.

        This method starts the interactive review process, allowing users to review
        and handle similar image pairs interactively.

        Args:
            similar_pairs: List of (img1, img2, similarity) tuples
        """
        notifier.debug(
            f"_start_interactive_review called with {len(similar_pairs)} similar pairs")

        # Update status
        self.ui_manager.update_progress(
            f"Interactive review: {len(similar_pairs)} duplicate(s) to process",
            0.0
        )
        notifier.debug("Status updated")

        # Store review state
        self.process_state = 'review'  # Set state to review
        self._review_index = 0
        self._review_similar_pairs = similar_pairs
        self._review_stopped = False
        notifier.debug("Review state initialized")

        # Show first duplicate
        notifier.debug("About to show first duplicate")
        self._display_next_similar_pair()
        notifier.debug("_display_next_similar_pair called")

    def _display_next_similar_pair(self):
        """
        Displays the next similar image pair in review mode (Phase 2: Review).

        This method shows the next similar image pair for the user to review
        and handle interactively.
        """
        # Check if review was stopped
        if self._review_stopped:
            self._handle_review_stopped()
            return

        if self._review_index >= len(self._review_similar_pairs):
            # Review complete
            self._complete_review_process()
            return

        # Get current similar pair
        img1, img2, similarity = self._review_similar_pairs[self._review_index]
        current = self._review_index + 1
        total = len(self._review_similar_pairs)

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
            self._review_index += 1
            self.app_window.after(100, self._display_next_similar_pair)
        else:
            # Archive selected image
            self._move_image_to_archive(choice)
            self._review_index += 1
            self.app_window.after(100, self._display_next_similar_pair)

    def _complete_review_process(self):
        """
        Completes the review process.

        This method finalizes the review process and updates the UI to reflect
        that all duplicates have been processed.
        """
        notifier.success("Review complete - All duplicates processed")
        self.ui_manager.update_progress(
            "Review complete - All duplicates have been processed",
            100.0
        )

        # Clean up review state
        self.process_state = 'idle'  # Reset state to idle
        if hasattr(self, '_review_similar_pairs'):
            delattr(self, '_review_similar_pairs')
        if hasattr(self, '_review_index'):
            delattr(self, '_review_index')
        if hasattr(self, '_review_stopped'):
            delattr(self, '_review_stopped')

        # Re-enable start button
        self.ui_manager.start_button.config(state='normal')
        if hasattr(self.ui_manager, 'stop_button'):
            self.ui_manager.stop_button.config(state='disabled')

    def _handle_review_stopped(self):
        """
        Handles the review process being stopped by the user.

        This method updates the UI and performs necessary cleanup when the review
        process is stopped by the user.
        """
        remaining = len(self._review_similar_pairs) - self._review_index
        notifier.info(
            f"Review stopped - {remaining} duplicate(s) not processed")
        self.ui_manager.update_progress_status(
            f"Review stopped - {remaining} duplicate(s) remaining"
        )

        # Clean up review state
        self.process_state = 'idle'  # Reset state to idle
        delattr(self, '_review_stopped')
        delattr(self, '_review_similar_pairs')
        delattr(self, '_review_index')

        # Re-enable start button
        self.ui_manager.start_button.config(state='normal')
        if hasattr(self.ui_manager, 'stop_button'):
            self.ui_manager.stop_button.config(state='disabled')

    def stop_similarity_process(self):
        """
        Stops the background comparison process or review.

        This method stops the background worker thread if it is running or stops
        the review process if it is in progress.
        """
        # Check process state
        if self.process_state == 'review':
            # Stop review process
            self._review_stopped = True
            notifier.info("Stopping review...")

            # Force stop the review by triggering choice_var
            self.ui_manager.force_stop_review()
            return

        elif self.process_state == 'comparing':
            # Stop worker thread if running
            if self.similarity_analysis_worker and self.similarity_analysis_worker.is_alive():
                notifier.info("Stopping comparison worker...")
                self.similarity_analysis_worker.stop()
                self.ui_manager.update_progress_status(
                    "Stopping comparison...")
                self.process_state = 'stopping'
            return

        # Nothing is running
        notifier.debug(
            f"No active process to stop (state: {self.process_state})")

    def _conclude_similarity_search(self):
        """
        Concludes the similarity search process.

        This method finalizes the similarity search process and updates the UI
        to reflect that the process is complete.
        """
        self.ui_manager.update_progress_status("Similarity search completed.")
        notifier.success("Similarity search completed")
        self.process_state = 'idle'  # Reset state to idle


def main():
    """
    Main entry point of the application.

    Creates a basic window and lets PhotoTwinApp configure it with user preferences.
    """
    try:
        notifier.info(f"{APP_NAME}-{VERSION} started...")

        # Create window with minimal configuration
        # PhotoTwinApp will load preferences and configure the window
        app_window = ttk.Window(title=f"{APP_NAME} {VERSION}")

        # Initialize app (loads preferences and configures window)
        app = PhotoTwinApp(app_window)
        app_window.mainloop()
    except Exception as e:
        notifier.error("An unexpected error occurred", exception=e)


if __name__ == "__main__":
    main()
