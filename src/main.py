#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PhotoTwinApp v1.0

PhotoTwinApp is a user-friendly application designed to help users identify and manage similar
images within a given folder.
By utilizing image hashes to compare files, the application detects duplicate or highly similar
images and moves them to a dedicated archive folder.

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

import src.config.constants as constants
from src.config.constants import APP_NAME, REQUIRED_LIBRARIES, VERSION
from src.config.settings_manager import SettingsManager
from src.core.similarity_analysis_hash_processor import \
    SimilarityAnalysisHashProcessor
from src.core.similarity_process_controller import SimilarityProcessController
from src.ui.ui_controller import UIController
from src.utils.app_notifier import notifier
from src.utils.file_utils import FileUtils


class PhotoTwinApp:
    """
    Main class for the PhotoTwinApp application.

    Attributes:
        app_window (Tk): The main window of the application.
        threshold (float): The similarity threshold for detecting similar images, in percentage.
        hash_size (int): The size for resizing images before hashing.
        required_libraries (dict): The libraries required for the application.
        image_folder (str): The path to the folder containing images.
        similarity_controller (SimilarityProcessController): Controller for similarity workflow.
        ui_controller (UIController): UI controller for orchestrating the interface.
        file_utils (FileUtils): Utility for file operations.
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

        # Load settings & constants (single loading point)
        self.settings = SettingsManager.load()
        self.constants = constants

        # INITIALIZE APPLICATION STATE
        # From preferences
        self.threshold = self.settings.threshold
        self.hash_size = self.settings.hash_size
        self.image_folder = self.settings.last_folder

        # From constants
        self.required_libraries = REQUIRED_LIBRARIES

        # CONFIGURE WINDOW (title, theme, size, position, icon)
        self._configure_app_window()

        # CHECK DEPENDENCIES
        self.verify_required_libraries()

        # INITIALIZE CORE COMPONENTS
        self.ui_controller = UIController(self.app_window, self, self.settings)
        self.file_utils = FileUtils()

        # INITIALIZE PERSISTENT HASH PROCESSOR (for LRU cache persistence)
        # This instance is shared across multiple similarity analyses to maintain cache
        self.similarity_hash_processor = SimilarityAnalysisHashProcessor()

        # INITIALIZE SIMILARITY CONTROLLER (after UI controller)
        self.similarity_controller = None  # Will be initialized when needed

        # BUILD USER INTERFACE
        self.ui_controller.setup_ui()

        # CONNECT NOTIFIER AND EVENT HANDLERS
        # Connect notifier to UI log widget for live logging
        notifier.set_ui_widget(
            self.ui_controller.log_manager.log_text, self.app_window)

        # Register cleanup handler for window close event
        self.app_window.protocol(
            "WM_DELETE_WINDOW", self.on_app_window_closing)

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

        Windows note: .ico files provide better taskbar/title bar support than .png
        """

        try:
            # For Windows .exe package, use icon embedded by PyInstaller
            if getattr(sys, 'frozen', False):
                self.app_window.iconbitmap(sys.executable)
                notifier.debug(
                    "Loaded window icon from PyInstaller executable")
            else:
                # Development mode: load icon from assets
                # Try .ico first (better Windows support), fallback to .png
                ico_path = "assets/icons/PhotoTwin_logo-icon-32.ico"
                png_path = "assets/icons/PhotoTwin_logo-icon-64.png"

                if os.path.exists(ico_path):
                    self.app_window.iconbitmap(ico_path)
                    notifier.debug(f"Loaded window icon from {ico_path}")
                elif os.path.exists(png_path):
                    # Keep reference to prevent garbage collection
                    self.window_icon = PhotoImage(file=png_path)
                    self.app_window.iconphoto(True, self.window_icon)
                    notifier.debug(f"Loaded window icon from {png_path}")
                else:
                    notifier.debug(
                        "No icon file found (tried .ico and .png), using default")
        except Exception as e:
            notifier.warning(f"Failed to set window icon: {e}")

        # Make window resizable
        self.app_window.resizable(True, True)

    def on_app_window_closing(self):
        """
        Perform cleanup operations and save preferences when the window is closed.
        """
        try:
            notifier.info("Cleaning up resources...")

            # Stop similarity controller if running
            if self.similarity_controller and self.similarity_controller.analysis_worker:
                if self.similarity_controller.analysis_worker.is_alive():
                    notifier.info("Stopping similarity worker...")
                    self.similarity_controller.analysis_worker.stop()
                    self.similarity_controller.analysis_worker.join(
                        timeout=2.0)

            # Save user preferences
            try:
                # Update preferences with current values
                self.settings.last_folder = self.image_folder if self.image_folder else ""
                notifier.debug(
                    f"Settings, saving last_folder: {self.settings.last_folder}")

                # Get similarity frame to retrieve threshold and hash_size
                similarity_frame = self.ui_controller.get_frame('similarity')
                if similarity_frame:
                    self.settings.threshold = float(
                        similarity_frame.threshold_entry.get())
                    self.settings.hash_size = int(
                        similarity_frame.hash_size_entry.get())
                    notifier.debug(
                        f"Settings, saving similarity parameters: threshold={self.settings.threshold}, hash_size={self.settings.hash_size}")

                # Save window size and position
                self.settings.window_size = (
                    self.app_window.winfo_width(), self.app_window.winfo_height())
                self.settings.window_position = (
                    self.app_window.winfo_x(), self.app_window.winfo_y())
                notifier.debug(
                    f"Settings, saving window geometry: size={self.settings.window_size}, position={self.settings.window_position}")

                # Theme is already saved in settings by SettingsFrame
                notifier.debug(
                    f"Settings, saving app theme: {self.settings.theme}")

                # Validate and save
                self.settings.validate()
                self.settings.save()

            except Exception as e:
                notifier.error("Error saving preferences", exception=e)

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
        notifier.debug("Verifies required libraries...")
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

        This method delegates to the SimilarityProcessController to handle
        the entire similarity workflow (Phase 1: Analysis → Phase 2: Review).
        """
        # Validate inputs
        if not self._check_user_inputs():
            return

        # Get similarity frame
        similarity_frame = self.ui_controller.get_frame('similarity')

        # Initialize controller with current settings
        self.similarity_controller = SimilarityProcessController(
            app_window=self.app_window,
            ui_frame=similarity_frame,  # Pass similarity frame as ui_frame
            image_folder=self.image_folder,
            threshold=self.threshold,
            hash_size=self.hash_size,
            file_utils=self.file_utils,
            use_kdtree_optimization=similarity_frame.use_lsh_var.get(),
            # Pass persistent hash processor for cache persistence
            hash_processor=self.similarity_hash_processor
        )

        # Inject the controller into the similarity frame for direct access
        similarity_frame.process_controller = self.similarity_controller

        # Start the similarity process
        self.similarity_controller.start()

    def _check_user_inputs(self):
        """
        Validates user inputs for threshold and hash size.

        This method ensures that the user inputs for threshold and hash size are valid
        and returns True if the inputs are valid, otherwise False.
        """
        try:
            similarity_frame = self.ui_controller.get_frame('similarity')
            if similarity_frame:
                self.threshold = float(similarity_frame.threshold_entry.get())
                self.hash_size = int(similarity_frame.hash_size_entry.get())
                return True
            else:
                notifier.error("Similarity frame not found", show_dialog=True)
                return False
        except ValueError:
            notifier.error(
                "Invalid Input: Please enter valid numbers for the threshold and hash size.",
                show_dialog=True
            )
            return False

    def go_to_previous_pair(self):
        """
        Go back to the previous image pair in review mode.

        Delegates to the SimilarityProcessController to handle going back.
        """
        if hasattr(self, 'similarity_controller') and self.similarity_controller:
            self.similarity_controller.go_to_previous_pair()
        else:
            notifier.warning("No active similarity process")

    def stop_similarity_process(self):
        """
        Stops the background comparison process or review.

        This method delegates to the SimilarityProcessController to stop
        the current similarity workflow.
        """
        if self.similarity_controller:
            self.similarity_controller.stop()
        else:
            notifier.debug("No active similarity process to stop")

    def close_app(self):
        """
        Clean up resources and close the application.

        Called when the user closes the window. Ensures proper cleanup
        of background processes and pending callbacks.
        """
        # Clean up similarity controller (cancel pending callbacks)
        if hasattr(self, 'similarity_controller') and self.similarity_controller:
            self.similarity_controller.cleanup()

        # Destroy the window
        self.app_window.destroy()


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
