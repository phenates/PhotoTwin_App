#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Similarity Frame

Frame for the similarity detection functionality.
"""

import os
import subprocess
import sys
from tkinter import BooleanVar

import ttkbootstrap as ttk
from PIL import Image, ImageTk
from ttkbootstrap.constants import *
from ttkbootstrap.tooltip import ToolTip
from ttkbootstrap.validation import *

from src.utils.app_notifier import notifier
from src.utils.metadata_viewer import MetadataViewer
from src.ui.sections import FolderSelectionSection
from src.config.constants import ARCHIVE_FOLDER_NAME


class SimilarityFrame(ttk.Frame):
    """
    Frame for similarity detection functionality.

    Responsibilities:
    - UI for folder selection
    - Similarity detection parameters
    - Start/stop analysis
    - Display results (image comparison)
    """

    def __init__(self, parent, controller):
        """
        Initialize the similarity frame.

        Args:
            parent: Parent widget
            controller: MainApp instance (application orchestrator)
        """
        super().__init__(parent)
        # Main application controller (for settings and global coordination)
        self.app_controller = controller

        # Process controller (will be injected by MainApp after creation)
        self.process_controller = None

        # Folder selection section (will be initialized in _setup_ui)
        self.folder_section = None

        # Current image state
        self.current_image_path1 = ""
        self.current_image_path2 = ""
        self.choice = None
        self._resize_after_id = None
        self._is_closing = False

        # Image rotation state (temporary, display only)
        self.rotation_angle = 0  # 0, 90, 180, 270 degrees

        # LSH optimization setting
        self.use_lsh_var = BooleanVar(value=False)

        # Font size for classic tkinter widget not configured via style
        self.font_size = controller.settings.font_size

        # Configure grid
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=0)  # Controls: fixed
        self.rowconfigure(2, weight=1)  # Comparison panel: expandable

        self._setup_ui()

    def _setup_ui(self):
        """Sets up the UI components."""
        # Row 1: Top controls (folder + parameters)
        self._setup_controls()

        # Row 2: Image comparison panel
        self._setup_review_panel()

    def _setup_controls(self):
        """Creates top controls for similarity search."""
        controls_frame = ttk.Frame(self)
        controls_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        # Configure grid weights
        controls_frame.columnconfigure(1, weight=1)  # Folder section
        controls_frame.columnconfigure(2, weight=2)  # Parameters section

        # Column 1: Folder selection
        self._setup_folder_section(controls_frame, row=1, column=1)

        # Column 2: Parameters and actions
        self._setup_parameters_section(controls_frame, row=1, column=2)

    def _setup_folder_section(self, parent, row, column):
        """Creates folder selection section with stats display."""
        self.folder_section = FolderSelectionSection(
            parent=parent,
            app_controller=self.app_controller,
            on_folder_selected=self._on_folder_selected,
            process_controller=self.process_controller
        )
        self.folder_section.create(row=row, column=column)

    def _on_folder_selected(self, folder_path):
        """
        Callback when a folder is selected.

        Args:
            folder_path: Path to the selected folder
        """
        # Enable start button
        self.start_button.config(state='normal')

    def _setup_parameters_section(self, parent, row, column):
        """Creates parameters and actions section."""
        section = ttk.Labelframe(parent, text=" Parameters & Actions ")
        section.grid(row=row, column=column, padx=5, pady=5, sticky='nsew')

        # Configure internal grid
        section.columnconfigure(1, weight=1)
        section.columnconfigure(2, weight=1)
        section.columnconfigure(3, weight=1)
        section.columnconfigure(4, weight=1)

        self._setup_parameters_widgets(section)
        self._setup_action_buttons(section)
        self._setup_progress_tracking(section)

    def _setup_parameters_widgets(self, parent):
        """Creates threshold and hash size inputs."""
        # Threshold
        ttk.Label(parent, text="Similarity Threshold (%):").grid(
            row=1, column=1, padx=5, pady=5, sticky='e'
        )

        self.threshold_entry = ttk.Entry(parent, width=5)
        self.threshold_entry.insert(0, str(self.app_controller.threshold))
        self.threshold_entry.grid(row=1, column=2, padx=5, pady=5, sticky='w')
        add_range_validation(self.threshold_entry, 50, 100, when='focus')
        ToolTip(
            self.threshold_entry,
            text="Similarity threshold (50-100%)\n• Higher values = stricter matching (fewer results)\n• Lower values = more permissive (more duplicates found)\n• Recommended: 90-95% for photos",
            bootstyle="info"
        )

        # Hash size
        ttk.Label(parent, text="Comparison Resolution:").grid(
            row=1, column=3, padx=5, pady=5, sticky='e'
        )

        self.hash_size_entry = ttk.Entry(parent, width=5)
        self.hash_size_entry.insert(0, str(self.app_controller.hash_size))
        self.hash_size_entry.grid(row=1, column=4, padx=5, pady=5, sticky='w')
        add_range_validation(self.hash_size_entry, 8, 16, when='focus')
        ToolTip(
            self.hash_size_entry,
            text="Hash size for image comparison (8-16)\n• Higher = more precise but slower\n• Lower = faster but less accurate\n• Recommended: 8 for standard use, 12-16 for high precision",
            bootstyle="info"
        )

        # K-d Tree Optimization checkbox
        self.lsh_checkbox = ttk.Checkbutton(
            parent,
            text=" Use K-d Tree Optimization  ",
            variable=self.use_lsh_var
        )
        self.lsh_checkbox.grid(
            row=1, column=5, columnspan=1, padx=5, pady=5, sticky='w')
        ToolTip(
            self.lsh_checkbox,
            text="K-d Tree Spatial Indexing Optimization\n"
                 "• Classic O(n²): Compares all image pairs (slow but guaranteed 100%)\n"
                 "• K-d Tree O(n log n): Uses spatial indexing (5-250× faster)\n"
                 "• Accuracy: 99%+ (much better than LSH)\n"
                 "• Recommended for datasets with >100 images\n"
                 "• Best balance of speed and precision",
            bootstyle="info"
        )

    def _setup_action_buttons(self, parent):
        """Creates Start and Stop buttons."""
        # Start button
        self.start_button = ttk.Button(
            parent,
            text="Start Finding Similarity",
            bootstyle="success",
            command=self.app_controller.start_similarity_process,
            state='disabled'
        )
        ToolTip(
            self.start_button,
            text="Start analyzing images to find duplicates\n• Compares all images in the selected folder\n• Uses perceptual hashing algorithm\n• Can be stopped at any time",
            bootstyle="info"
        )
        self.start_button.grid(
            row=2, column=1, columnspan=2, padx=5, pady=5, sticky='ew')

        # Stop button
        self.stop_button = ttk.Button(
            parent,
            text="Stop",
            bootstyle="danger-outline",
            command=self.app_controller.stop_similarity_process,
            state='disabled'
        )
        ToolTip(
            self.stop_button,
            text="Stop the current similarity search\n• Safely interrupts the analysis\n• Progress is saved up to the current pair",
            bootstyle="info"
        )
        self.stop_button.grid(
            row=2, column=4, columnspan=2, padx=5, pady=5, sticky='ew')

    def _setup_progress_tracking(self, parent):
        """Creates progress tracking with progress bar."""
        progress_container = ttk.Frame(parent)
        progress_container.grid(
            row=3, column=1, columnspan=5, padx=5, pady=5, sticky='ew')
        progress_container.grid_columnconfigure(1, weight=1)

        # font_size = self.controller.settings.font_size

        # Floodgauge: Modern progress indicator
        self.progress_bar = ttk.Floodgauge(
            progress_container,
            bootstyle="info",
            font=("Helvetica", self.font_size, "bold"),
            thickness=20,
            mode='determinate',
            maximum=100,
            value=0,
            text="Status: Idle"
        )
        self.progress_bar.grid(row=1, column=1, sticky='ew', pady=2)

        # Internal state
        self._progress_status = "Status: Idle"
        self._progress_value = 0.0
        self._show_percentage = True  # Controls if percentage is displayed

    def _setup_review_panel(self):
        """Creates the image comparison panel with compact layout."""
        self.image_frame = ttk.Labelframe(self, text=" Image Comparison ")
        self.image_frame.grid(row=2, column=1, padx=5, pady=5, sticky='nsew')

        # Configure grid - compact 2-column layout
        self.image_frame.columnconfigure(1, weight=1)  # Left image: expandable
        self.image_frame.columnconfigure(
            2, weight=1)  # Right image: expandable
        # Images: expandable (maximum space)
        self.image_frame.rowconfigure(1, weight=0)     # Info line: fixed
        self.image_frame.rowconfigure(2, weight=1)     # age: expandable
        self.image_frame.rowconfigure(3, weight=0)     # Controls line: fixed

        self._setup_info_line()
        self._setup_image_displays()
        self._setup_compact_controls()

    def _setup_info_line(self):
        """Creates compact info line: filename1 (Metadata) | similarity | (Metadata) filename2."""
        info_container = ttk.Frame(self.image_frame)
        info_container.grid(row=1, column=1, columnspan=2,
                            sticky='ew', pady=(5, 0))

        # Configure grid for 5-column layout
        info_container.columnconfigure(1, weight=1)  # Left filename
        # Left Metadata button (fixed)
        info_container.columnconfigure(2, weight=1)
        info_container.columnconfigure(
            3, weight=0)  # Center similarity (fixed)
        # Right Metadata button (fixed)
        info_container.columnconfigure(4, weight=1)
        info_container.columnconfigure(5, weight=1)  # Right filename

        # Column 1: Left filename
        self.image_name_label1 = ttk.Label(
            info_container,
            text="",
            style="TLabel",
            anchor='e'
        )
        self.image_name_label1.grid(row=1, column=1, padx=(5, 2), sticky='e')

        # Column 2: Left Metadata button (link style)
        self.metadata_button1 = ttk.Button(
            info_container,
            text="(Metadata)",
            bootstyle="info-link",
            command=lambda: self.show_metadata(self.current_image_path1)
        )
        ToolTip(
            self.metadata_button1,
            text="Display detailed EXIF metadata for the LEFT image\n• Camera settings, GPS location, date/time\n• File properties and dimensions\n• Helps decide which image to keep",
            bootstyle="info"
        )
        self.metadata_button1.grid(row=1, column=2, padx=2, sticky='w')
        self.metadata_button1.grid_remove()

        # Column 3: Center - Similarity score
        self.info_label = ttk.Label(
            info_container,
            text="",
            style="TLabel",
            bootstyle="success",
            anchor='center'
        )
        self.info_label.grid(row=1, column=3, padx=15)

        # Column 4: Right filename
        self.image_name_label2 = ttk.Label(
            info_container,
            text="",
            style="TLabel",
            anchor='w'
        )
        self.image_name_label2.grid(row=1, column=4, padx=(2, 5), sticky='e')

        # Column 5: Right Metadata button (link style)
        self.metadata_button2 = ttk.Button(
            info_container,
            text="(Metadata)",
            bootstyle="info-link",
            command=lambda: self.show_metadata(self.current_image_path2)
        )
        ToolTip(
            self.metadata_button2,
            text="Display detailed EXIF metadata for the RIGHT image\n• Camera settings, GPS location, date/time\n• File properties and dimensions\n• Helps decide which image to keep",
            bootstyle="info"
        )
        self.metadata_button2.grid(row=1, column=5, padx=2, sticky='w')
        self.metadata_button2.grid_remove()

    def _setup_image_displays(self):
        """Creates image display labels in 2-column layout."""
        self.image_label1 = ttk.Label(self.image_frame)
        self.image_label1.grid(row=2, column=1, padx=5, pady=5, sticky='nsew')

        self.image_label2 = ttk.Label(self.image_frame)
        self.image_label2.grid(row=2, column=2, padx=5, pady=5, sticky='nsew')

    def _setup_compact_controls(self):
        """Creates control buttons matching keyboard arrow layout."""
        controls_container = ttk.Frame(self.image_frame)
        controls_container.grid(
            row=3, column=1, columnspan=2, sticky='ew', pady=5)

        # Configure grid: 6 columns for keyboard-style layout
        # Layout mirrors keyboard arrows:
        #           | Previous (↑) |
        # | Archive L (←) | Skip (↓) | Archive R (→) |
        # Plus: Open and Rotate on the right
        for i in range(1, 7):
            controls_container.columnconfigure(i, weight=1)

        # === KEYBOARD-STYLE CONTROLS (matching arrow key layout) ===

        # Column 1: Open Images
        self.open_button = ttk.Button(
            controls_container,
            text="Open",
            bootstyle="info",
            command=self.open_images
        )
        ToolTip(
            self.open_button,
            text="Open both images in your default image viewer\n• Allows closer inspection at full resolution\n• Opens in separate windows for side-by-side comparison",
            bootstyle="info"
        )
        self.open_button.grid(row=1, column=1, padx=2, sticky='we')
        self.open_button.grid_remove()

        # Column 2: Archive Image 1 (Left Arrow ←)
        self.archive_button1 = ttk.Button(
            controls_container,
            text="Archive Left ◀",
            bootstyle="warning",
            command=lambda: self.set_archive_choice(self.current_image_path1)
        )
        ToolTip(
            self.archive_button1,
            text="Archive the LEFT image (move to 'archived' subfolder)\n• Keyboard shortcut: ← (Left Arrow)\n• The image will be moved, not deleted\n• Can be restored manually from the archive folder",
            bootstyle="info"
        )
        self.archive_button1.grid(row=1, column=2, padx=2, sticky='we')
        self.archive_button1.grid_remove()

        # Column 3: Previous (Up Arrow ↑)
        self.previous_button = ttk.Button(
            controls_container,
            text="Previous ▲",
            bootstyle="primary",
            state='disabled',
            command=self.go_to_previous
        )
        ToolTip(
            self.previous_button,
            text="Go back to previous comparison pair\n• Keyboard shortcut: ↑ (Up Arrow)\n• Undoes archiving action if applicable\n• Allows reviewing previous decisions",
            bootstyle="info"
        )
        self.previous_button.grid(row=1, column=3, padx=2, sticky='we')
        self.previous_button.grid_remove()

        # Column 4: Skip (Down Arrow ↓)
        self.skip_button = ttk.Button(
            controls_container,
            text="Skip ▼",
            bootstyle="primary",
            command=self.skip_operation
        )
        ToolTip(
            self.skip_button,
            text="Skip this pair and move to the next comparison\n• Keyboard shortcut: ↓ (Down Arrow)\n• No action will be taken on these images\n• You can review them later if needed",
            bootstyle="info"
        )
        self.skip_button.grid(row=1, column=4, padx=2, sticky='we')
        self.skip_button.grid_remove()

        # Column 5: Archive Image 2 (Right Arrow →)
        self.archive_button2 = ttk.Button(
            controls_container,
            text="Archive Right ▶",
            bootstyle="warning",
            command=lambda: self.set_archive_choice(self.current_image_path2)
        )
        ToolTip(
            self.archive_button2,
            text="Archive the RIGHT image (move to 'archived' subfolder)\n• Keyboard shortcut: → (Right Arrow)\n• The image will be moved, not deleted\n• Can be restored manually from the archive folder",
            bootstyle="info"
        )
        self.archive_button2.grid(row=1, column=5, padx=2, sticky='we')
        self.archive_button2.grid_remove()

        # Column 6: Rotate
        self.rotate_button = ttk.Button(
            controls_container,
            text="Rotate ↻",
            bootstyle="info",
            command=self.rotate_images
        )
        ToolTip(
            self.rotate_button,
            text="Rotate both images 90° clockwise\n• Keyboard shortcut: R\n• Temporary rotation for visual comparison\n• Does not modify the actual image files",
            bootstyle="info"
        )
        self.rotate_button.grid(row=1, column=6, padx=2, sticky='we')
        self.rotate_button.grid_remove()

    def go_to_previous(self):
        """
        Go back to the previous image pair.

        Calls the process controller directly to move back one step in review.
        If the previous action was archiving an image, it will be restored.
        """
        if self.process_controller:
            self.process_controller.go_to_previous_pair()
        else:
            notifier.warning("Process controller not initialized")

    def rotate_images(self):
        """
        Rotate both displayed images by 90° clockwise.

        This is a temporary visual rotation only - does not modify the actual files.
        Rotates through 0° → 90° → 180° → 270° → 0°
        """
        # Increment rotation by 90 degrees
        self.rotation_angle = (self.rotation_angle + 90) % 360

        # Re-display the current images with new rotation
        if self.current_image_path1 and self.current_image_path2:
            self._refresh_image_display()
        else:
            notifier.warning("No images to rotate")

    def _update_previous_button_state(self):
        """
        Update the state of the Previous button based on review history.

        The button is enabled only if there's history to go back to.
        """
        # Direct access to process controller (no traversal!)
        if self.process_controller and hasattr(self.process_controller, 'review_history'):
            # Enable button if there's history
            if len(self.process_controller.review_history) > 0:
                self.previous_button.config(state='normal')
            else:
                self.previous_button.config(state='disabled')
        else:
            # Process controller not initialized or no history tracking
            self.previous_button.config(state='disabled')

    def setup_keyboard_shortcuts(self, window):
        """
        Binds keyboard shortcuts matching keyboard arrow layout.

        Keyboard schema:
                |   Up (↑)   |
        | Left (←) | Down (↓) | Right (→) |
                |     R      |

        Args:
            window: Main window to bind shortcuts to
        """
        window.bind('<Left>', lambda _: self.set_archive_choice(
            self.current_image_path1))
        window.bind('<Right>', lambda _: self.set_archive_choice(
            self.current_image_path2))
        window.bind('<Down>', lambda _: self.skip_operation())
        window.bind('<Up>', lambda _: self.go_to_previous())
        window.bind('<r>', lambda _: self.rotate_images())
        window.bind('<R>', lambda _: self.rotate_images())

    def _get_display_path(self, full_path, root_folder, max_levels=3):
        """
        Get a display-friendly relative path with truncation.

        Args:
            full_path: Absolute path to the image
            root_folder: Root folder path (to calculate relative path)
            max_levels: Maximum number of directory levels to display (default: 3)

        Returns:
            tuple: (display_path, full_relative_path) where display_path may be truncated
        """
        try:
            # Calculate relative path from root
            rel_path = os.path.relpath(full_path, root_folder)

            # Split path into components
            parts = rel_path.split(os.sep)

            # If path has more levels than max_levels, truncate
            if len(parts) > max_levels:
                # Keep last max_levels parts and add "..." prefix
                truncated_parts = ['...'] + parts[-(max_levels):]
                display_path = os.sep.join(truncated_parts)
            else:
                display_path = rel_path

            return display_path, rel_path
        except Exception as e:
            # Fallback to basename if relative path calculation fails
            notifier.debug(f"Error calculating relative path: {e}")
            basename = os.path.basename(full_path)
            return basename, basename


    def update_progress_status(self, text: str, show_percentage: bool = True):
        """
        Updates the status text of the progress bar.

        Args:
            text: Status text to display
            show_percentage: If True, shows percentage. If False, shows only text (for blocking operations).
        """
        self._progress_status = text
        self._show_percentage = show_percentage
        self._refresh_progress_display()

    def update_progress_value(self, percentage: float):
        """Updates the progress value (0-100%)."""
        self._progress_value = percentage
        self._show_percentage = True  # Always show percentage when updating value
        self._refresh_progress_display()

    def update_progress(self, text: str, percentage: float):
        """Updates both status text and progress value."""
        self._progress_status = text
        self._progress_value = percentage
        self._show_percentage = True  # Always show percentage when both are updated
        self._refresh_progress_display()

    def _refresh_progress_display(self):
        """Internal method to update the Floodgauge display."""
        # Combine text based on _show_percentage flag
        if self._show_percentage:
            combined_text = f"{self._progress_status} - {self._progress_value:.1f}%"
        else:
            combined_text = self._progress_status

        if self._progress_value >= 100:
            bootstyle = "success"
        elif "Reviewing" in self._progress_status or "Review" in self._progress_status:
            bootstyle = "primary"
        else:
            bootstyle = "info"

        self.progress_bar.configure(
            text=combined_text,
            value=self._progress_value,
            bootstyle=bootstyle
        )

    def show_images(self, image_path1, image_path2, similarity_score, root_folder=None):
        """
        Displays two images side by side with similarity score.

        Args:
            image_path1: Path to first image
            image_path2: Path to second image
            similarity_score: Similarity score in percentage
            root_folder: Root folder path for calculating relative paths (optional)

        Returns:
            Path of selected image to archive, or None if skipped
        """
        self.current_image_path1 = image_path1
        self.current_image_path2 = image_path2
        self.current_similarity_score = similarity_score

        # Reset rotation angle when showing new images
        self.rotation_angle = 0

        # Display the images
        self._refresh_image_display()

        # Update labels with relative paths
        if root_folder:
            # Get display paths (truncated) and full relative paths (for tooltip)
            display_path1, full_rel_path1 = self._get_display_path(image_path1, root_folder)
            display_path2, full_rel_path2 = self._get_display_path(image_path2, root_folder)

            self.image_name_label1.config(text=display_path1)
            self.image_name_label2.config(text=display_path2)

            # Add tooltips with full relative paths
            if hasattr(self, '_tooltip1'):
                self._tooltip1 = None  # Clear old tooltip
            if hasattr(self, '_tooltip2'):
                self._tooltip2 = None

            self._tooltip1 = ToolTip(
                self.image_name_label1,
                text=full_rel_path1,
                bootstyle="info"
            )
            self._tooltip2 = ToolTip(
                self.image_name_label2,
                text=full_rel_path2,
                bootstyle="info"
            )
        else:
            # Fallback to basename if no root folder provided
            self.image_name_label1.config(text=os.path.basename(image_path1))
            self.image_name_label2.config(text=os.path.basename(image_path2))

        self.info_label.config(
            text=f"Similarity: {similarity_score:.2f}%")

        # Display Metadata buttons (in info line)
        self.metadata_button1.grid()
        self.metadata_button2.grid()

        # Display control buttons (keyboard layout)
        self.archive_button1.grid()
        self.previous_button.grid()
        self.skip_button.grid()
        self.archive_button2.grid()
        self.open_button.grid()
        self.rotate_button.grid()

        # Enable Previous button (will be enabled/disabled based on history)
        self._update_previous_button_state()

        self.choice_var = BooleanVar()
        self.winfo_toplevel().wait_variable(self.choice_var)

        return self.choice

    def _refresh_image_display(self):
        """
        Refresh the display of both images with current rotation angle.

        This method loads and displays the images, applying the current rotation
        if any. Called when showing new images or when rotating existing ones.
        """
        try:
            img1 = Image.open(self.current_image_path1)
            img2 = Image.open(self.current_image_path2)
        except Exception as e:
            notifier.error("Error opening images", exception=e)
            return

        # Apply rotation if needed
        if self.rotation_angle != 0:
            img1 = img1.rotate(-self.rotation_angle, expand=True)
            img2 = img2.rotate(-self.rotation_angle, expand=True)

        # Get frame dimensions
        frame_width = self.image_frame.winfo_width() // 2 - 20
        frame_height = self.image_frame.winfo_height() - 60

        # Resize images
        img1.thumbnail((frame_width, frame_height), Image.Resampling.LANCZOS)
        img2.thumbnail((frame_width, frame_height), Image.Resampling.LANCZOS)

        self.img1_tk = ImageTk.PhotoImage(img1)
        self.img2_tk = ImageTk.PhotoImage(img2)

        self.image_label1.config(image=self.img1_tk)
        self.image_label2.config(image=self.img2_tk)

    def set_archive_choice(self, selected_image_path):
        """Sets the selected image to be archived."""
        self.choice = selected_image_path
        self.choice_var.set(True)

    def skip_operation(self):
        """Skips the current operation."""
        self.choice = None
        self.choice_var.set(True)

    def force_stop_review(self):
        """Forces review to stop."""
        if hasattr(self, 'choice_var') and hasattr(self, 'choice'):
            self.choice = None
            self.choice_var.set(True)
            self.winfo_toplevel().update_idletasks()

    def show_metadata(self, image_path):
        """Display metadata information for an image."""
        try:
            if not image_path or not os.path.exists(image_path):
                notifier.error(
                    "Image file not found or not selected.", show_dialog=True)
                return

            viewer = MetadataViewer(self.winfo_toplevel(), image_path)
            viewer.show()
        except Exception as e:
            notifier.error("Failed to display metadata", exception=e)

    def open_images(self):
        """Opens compared images using default OS program."""
        try:
            if sys.platform == "win32":
                os.startfile(self.current_image_path1)
                os.startfile(self.current_image_path2)
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.run([opener, self.current_image_path1])
                subprocess.run([opener, self.current_image_path2])
        except Exception as e:
            notifier.error("Failed to open images", exception=e)

    def show_summary(self, stats: dict):
        """
        Display a summary page of the similarity process.

        Args:
            stats: Dictionary with statistics:
                - total_images: Total images analyzed
                - duplicates_found: Number of duplicate pairs found
                - images_archived: Number of images archived
                - hash_time: Time for hash calculation (seconds)
                - analysis_time: Time for analysis (seconds)
                - total_time: Total time (seconds)
                - algorithm: Algorithm used (Classic O(n²) or K-d Tree)
        """
        # Clear current images
        self.image_label1.config(image='')
        self.image_label2.config(image='')
        self.image_name_label1.config(text='')
        self.image_name_label2.config(text='')
        self.info_label.config(text='')

        # Hide all control buttons
        self.metadata_button1.grid_remove()
        self.metadata_button2.grid_remove()
        self.archive_button1.grid_remove()
        self.previous_button.grid_remove()
        self.skip_button.grid_remove()
        self.archive_button2.grid_remove()
        self.open_button.grid_remove()
        self.rotate_button.grid_remove()

        # Create summary frame in the image comparison area
        summary_frame = ttk.Frame(self.image_frame)
        summary_frame.grid(row=2, column=1, columnspan=2,
                           padx=20, pady=20, sticky='nsew')

        # Title
        title_label = ttk.Label(
            summary_frame,
            text="✓ Similarity Analysis Complete",
            font=("Helvetica", self.font_size + 4, "bold"),
            bootstyle="success"
        )
        title_label.pack(pady=(0, 20))

        # Statistics cards
        stats_container = ttk.Frame(summary_frame)
        stats_container.pack(fill='both', expand=True)

        # Configure 2x2 grid for statistics
        for i in range(2):
            stats_container.columnconfigure(i, weight=1)
            stats_container.rowconfigure(i, weight=1)

        # Card 1: Images Analyzed
        self._create_stat_card(
            stats_container,
            "Images Analyzed",
            str(stats.get('total_images', 0)),
            "📁",
            row=0, column=0
        )

        # Card 2: Duplicates Found
        self._create_stat_card(
            stats_container,
            "Duplicates Found",
            str(stats.get('duplicates_found', 0)),
            "🔍",
            row=0, column=1
        )

        # Card 3: Images Archived
        self._create_stat_card(
            stats_container,
            "Images Archived",
            str(stats.get('images_archived', 0)),
            "📦",
            row=1, column=0
        )

        # Card 4: Total Time
        total_time = stats.get('total_time', 0)
        time_text = f"{total_time:.1f}s"
        if total_time >= 60:
            minutes = int(total_time // 60)
            seconds = int(total_time % 60)
            time_text = f"{minutes}m {seconds}s"

        self._create_stat_card(
            stats_container,
            "Processing Time",
            time_text,
            "⏱️",
            row=1, column=1
        )

        # Archive folders section (if any archives were created)
        archive_folders = stats.get('archive_folders', {})
        root_folder = stats.get('root_folder', None)
        if archive_folders:
            self._create_archive_folders_section(
                summary_frame, archive_folders, root_folder)

        # Performance details
        details_frame = ttk.Labelframe(
            summary_frame, text=" Performance Details ")
        details_frame.pack(fill='x', pady=(20, 0))

        algorithm = stats.get('algorithm', 'Unknown')
        hash_time = stats.get('hash_time', 0)
        analysis_time = stats.get('analysis_time', 0)

        details_text = (
            f"Algorithm: {algorithm}\n"
            f"Hash Calculation: {hash_time:.2f}s\n"
            f"Analysis/Comparison: {analysis_time:.2f}s"
        )

        details_label = ttk.Label(
            details_frame,
            text=details_text,
            justify='left',
            padding=10
        )
        details_label.pack()

        # Store reference to remove later
        self._summary_frame = summary_frame

    def _create_archive_folders_section(self, parent, archive_folders: dict, root_folder=None):
        """
        Create a section showing archive folders with clickable links.

        Args:
            parent: Parent widget
            archive_folders: Dictionary {archive_folder_path: images_count}
            root_folder: Root folder path for calculating relative paths (optional)
        """
        archive_frame = ttk.Labelframe(
            parent, text=" 📦 Archive Folders ")
        archive_frame.pack(fill='x', pady=(20, 0))

        # Info text
        info_label = ttk.Label(
            archive_frame,
            text=f"Images were archived in {len(archive_folders)} folder(s). Click to open:",
            padding=(10, 5, 10, 5)
        )
        info_label.pack(anchor='w')

        # List of archive folders with clickable links
        links_container = ttk.Frame(archive_frame)
        links_container.pack(fill='x', padx=10, pady=(0, 10))

        for idx, (folder_path, count) in enumerate(sorted(archive_folders.items())):
            # Create a frame for each archive folder
            folder_frame = ttk.Frame(links_container)
            folder_frame.pack(fill='x', pady=2, anchor='w')

            # Calculate relative path for display
            if root_folder:
                try:
                    # Get parent folder of the archive (the source folder)
                    source_folder = os.path.dirname(folder_path)
                    # Calculate relative path from root
                    rel_path = os.path.relpath(source_folder, root_folder)

                    # Build display text with relative path
                    if rel_path == '.':
                        # Archive is directly in root folder
                        link_text = f"📁 {ARCHIVE_FOLDER_NAME} ({count} image{'s' if count > 1 else ''})"
                    else:
                        # Archive is in a subfolder
                        link_text = f"📁 {rel_path}/{ARCHIVE_FOLDER_NAME} ({count} image{'s' if count > 1 else ''})"
                except Exception:
                    # Fallback to basename if relative path calculation fails
                    folder_name = os.path.basename(os.path.dirname(folder_path))
                    if not folder_name:
                        folder_name = "Root"
                    link_text = f"📁 {folder_name}/{ARCHIVE_FOLDER_NAME} ({count} image{'s' if count > 1 else ''})"
            else:
                # Fallback to basename if no root folder provided
                folder_name = os.path.basename(os.path.dirname(folder_path))
                if not folder_name:
                    folder_name = "Root"
                link_text = f"📁 {folder_name}/{ARCHIVE_FOLDER_NAME} ({count} image{'s' if count > 1 else ''})"

            folder_link = ttk.Button(
                folder_frame,
                text=link_text,
                bootstyle="info-link",
                command=lambda path=folder_path: self._open_folder(path)
            )
            folder_link.pack(side='left')

            ToolTip(
                folder_link,
                text=f"Open folder: {folder_path}",
                bootstyle="info"
            )

    def _open_folder(self, folder_path: str):
        """
        Open a folder in the file explorer.

        Args:
            folder_path: Path to the folder to open
        """
        try:
            if sys.platform == "win32":
                os.startfile(folder_path)
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.run([opener, folder_path])
        except Exception as e:
            notifier.error(
                f"Failed to open folder: {folder_path}", exception=e)

    def _create_stat_card(self, parent, title, value, icon, row, column):
        """Create a statistics card."""
        card = ttk.Frame(parent)
        card.grid(row=row, column=column, padx=10, pady=10, sticky='nsew')

        # Icon + Value (large)
        value_frame = ttk.Frame(card)
        value_frame.pack(pady=(10, 5))

        icon_label = ttk.Label(
            value_frame,
            text=icon,
            font=("Segoe UI Emoji", self.font_size + 20)
        )
        icon_label.pack(side='left', padx=5)

        value_label = ttk.Label(
            value_frame,
            text=value,
            font=("Helvetica", self.font_size + 8, "bold"),
            bootstyle="info"
        )
        value_label.pack(side='left', padx=5)

        # Title (small)
        title_label = ttk.Label(
            card,
            text=title,
            font=("Helvetica", self.font_size)
        )
        title_label.pack(pady=(0, 10))

    def clear_summary(self):
        """Clear the summary page if displayed."""
        if hasattr(self, '_summary_frame') and self._summary_frame:
            self._summary_frame.destroy()
            self._summary_frame = None

    def on_show(self):
        """Called when the frame is displayed."""
        # Clear any previous summary
        self.clear_summary()

        # Restore folder path and stats if available
        if self.folder_section:
            self.folder_section.restore_folder_display()
            if self.app_controller.image_folder:
                self.start_button.config(state='normal')
