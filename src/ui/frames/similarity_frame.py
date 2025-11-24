#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Similarity Frame

Frame for the similarity detection functionality.
"""

import os
import subprocess
import sys
from tkinter import BooleanVar, filedialog

import ttkbootstrap as ttk
from PIL import Image, ImageTk
from ttkbootstrap.constants import *
from ttkbootstrap.tooltip import ToolTip
from ttkbootstrap.validation import *

from src.utils.app_notifier import notifier
from src.utils.metadata_viewer import MetadataViewer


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
            controller: Application controller
        """
        super().__init__(parent)
        self.controller = controller
        self.current_image_path1 = ""
        self.current_image_path2 = ""
        self.choice = None
        self._resize_after_id = None
        self._is_closing = False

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
        self._setup_comparison_panel()

    def _setup_controls(self):
        """Creates top controls for similarity search."""
        controls_frame = ttk.Frame(self)
        controls_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        # Configure grid weights
        controls_frame.columnconfigure(1, weight=1)  # Folder section
        controls_frame.columnconfigure(2, weight=3)  # Parameters section

        # Column 1: Folder selection
        self._setup_folder_section(controls_frame, row=1, column=1)

        # Column 2: Parameters and actions
        self._setup_parameters_section(controls_frame, row=1, column=2)

    def _setup_folder_section(self, parent, row, column):
        """Creates folder selection section."""
        section = ttk.Labelframe(parent, text=" Folder: ")
        section.grid(row=row, column=column, padx=5, pady=5, sticky='nsew')
        section.columnconfigure(1, weight=1)

        # Button
        select_btn = ttk.Button(
            section,
            text="Select Image Folder",
            bootstyle="primary",
            command=self.select_folder
        )
        ToolTip(
            select_btn,
            text="Select the folder containing images to analyze",
            bootstyle="info"
        )
        select_btn.grid(row=1, column=1, pady=5, padx=5)

        # Path label
        self.folder_path_label = ttk.Label(
            section,
            text="No folder selected",
            wraplength=550
        )
        self.folder_path_label.grid(
            row=2, column=1, padx=5, pady=5, sticky='ew')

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
        self.threshold_entry.insert(0, str(self.controller.threshold))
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
        self.hash_size_entry.insert(0, str(self.controller.hash_size))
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
            text="Use K-d Tree Optimization ",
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
            command=self.controller.start_similarity_process,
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
            command=self.controller.stop_similarity_process,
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

    def _setup_comparison_panel(self):
        """Creates the image comparison panel."""
        self.image_frame = ttk.Labelframe(self, text=" Image Comparison ")
        self.image_frame.grid(row=2, column=1, padx=5, pady=5, sticky='nsew')

        # Configure grid
        self.image_frame.columnconfigure(1, weight=1)  # Left: expandable
        self.image_frame.columnconfigure(2, weight=0)  # Center: fixed
        self.image_frame.columnconfigure(3, weight=1)  # Right: expandable
        self.image_frame.rowconfigure(1, weight=1)     # Images: expandable

        self._setup_image_displays()
        self._setup_image_labels()
        self._setup_archive_controls()
        self._setup_metadata_controls()
        self._setup_open_button()

    def _setup_image_displays(self):
        """Creates image display labels."""
        self.image_label1 = ttk.Label(self.image_frame)
        self.image_label1.grid(row=1, column=1, padx=0, pady=5)

        self.image_label2 = ttk.Label(self.image_frame)
        self.image_label2.grid(row=1, column=3, padx=0, pady=5)

    def _setup_image_labels(self):
        """Creates filename and similarity labels."""
        self.image_name_label1 = ttk.Label(
            self.image_frame,
            style="TLabel"
        )
        self.image_name_label1.grid(row=2, column=1, padx=0, pady=5)

        self.info_label = ttk.Label(self.image_frame, text="")
        self.info_label.grid(row=2, column=1, columnspan=3, pady=5)

        self.image_name_label2 = ttk.Label(
            self.image_frame,
            style="TLabel"
        )
        self.image_name_label2.grid(row=2, column=3, padx=0, pady=5)

    def _setup_archive_controls(self):
        """Creates Archive and Skip buttons."""
        self.archive_button1 = ttk.Button(
            self.image_frame,
            text="Archive Image (◀)",
            bootstyle="warning",
            command=lambda: self.set_archive_choice(self.current_image_path1)
        )
        ToolTip(
            self.archive_button1,
            text="Archive the LEFT image (move to 'archived' subfolder)\n• Keyboard shortcut: ← (Left Arrow)\n• The image will be moved, not deleted\n• Can be restored manually from the archive folder",
            bootstyle="info"
        )
        self.archive_button1.grid(row=3, column=1, pady=5)
        self.archive_button1.grid_remove()

        self.skip_button = ttk.Button(
            self.image_frame,
            text="Skip (▼)",
            bootstyle="primary",
            command=self.skip_operation
        )
        ToolTip(
            self.skip_button,
            text="Skip this pair and move to the next comparison\n• Keyboard shortcut: ↓ (Down Arrow)\n• No action will be taken on these images\n• You can review them later if needed",
            bootstyle="info"
        )
        self.skip_button.grid(row=3, column=2, pady=5)
        self.skip_button.grid_remove()

        self.archive_button2 = ttk.Button(
            self.image_frame,
            text="Archive Image (▶)",
            bootstyle="warning",
            command=lambda: self.set_archive_choice(self.current_image_path2)
        )
        ToolTip(
            self.archive_button2,
            text="Archive the RIGHT image (move to 'archived' subfolder)\n• Keyboard shortcut: → (Right Arrow)\n• The image will be moved, not deleted\n• Can be restored manually from the archive folder",
            bootstyle="info"
        )
        self.archive_button2.grid(row=3, column=3, pady=5)
        self.archive_button2.grid_remove()

    def _setup_metadata_controls(self):
        """Creates Show Metadata buttons."""
        self.metadata_button1 = ttk.Button(
            self.image_frame,
            text="Show Metadata",
            bootstyle="info-outline",
            command=lambda: self.show_metadata(self.current_image_path1)
        )
        ToolTip(
            self.metadata_button1,
            text="Display detailed EXIF metadata for the LEFT image\n• Camera settings, GPS location, date/time\n• File properties and dimensions\n• Helps decide which image to keep",
            bootstyle="info"
        )
        self.metadata_button1.grid(row=4, column=1, pady=5)
        self.metadata_button1.grid_remove()

        self.metadata_button2 = ttk.Button(
            self.image_frame,
            text="Show Metadata",
            bootstyle="info-outline",
            command=lambda: self.show_metadata(self.current_image_path2)
        )
        ToolTip(
            self.metadata_button2,
            text="Display detailed EXIF metadata for the RIGHT image\n• Camera settings, GPS location, date/time\n• File properties and dimensions\n• Helps decide which image to keep",
            bootstyle="info"
        )
        self.metadata_button2.grid(row=4, column=3, pady=5)
        self.metadata_button2.grid_remove()

    def _setup_open_button(self):
        """Creates Open Images button."""
        self.open_button = ttk.Button(
            self.image_frame,
            text="Open Images",
            bootstyle="info",
            command=self.open_images
        )
        ToolTip(
            self.open_button,
            text="Open both images in your default image viewer\n• Allows closer inspection at full resolution\n• Opens in separate windows for side-by-side comparison",
            bootstyle="info"
        )
        self.open_button.grid(row=4, column=2, pady=5)
        self.open_button.grid_remove()

    def setup_keyboard_shortcuts(self, window):
        """
        Binds keyboard shortcuts.

        Args:
            window: Main window to bind shortcuts to
        """
        window.bind('<Left>', lambda _: self.set_archive_choice(
            self.current_image_path1))
        window.bind('<Right>', lambda _: self.set_archive_choice(
            self.current_image_path2))
        window.bind('<Down>', lambda _: self.skip_operation())

    def select_folder(self):
        """Opens dialog to select folder containing images."""
        try:
            initial_dir = self.controller.image_folder if self.controller.image_folder else None
            self.controller.image_folder = filedialog.askdirectory(
                initialdir=initial_dir)
            if self.controller.image_folder:
                self.folder_path_label.config(
                    text=f"Folder selected: {self.controller.image_folder}"
                )
                self.start_button.config(state='normal')
        except Exception as e:
            notifier.error("Failed to select folder", exception=e)

    def update_progress_status(self, text: str):
        """Updates the status text of the progress bar."""
        self._progress_status = text
        self._refresh_progress_display()

    def update_progress_value(self, percentage: float):
        """Updates the progress value (0-100%)."""
        self._progress_value = percentage
        self._refresh_progress_display()

    def update_progress(self, text: str, percentage: float):
        """Updates both status text and progress value."""
        self._progress_status = text
        self._progress_value = percentage
        self._refresh_progress_display()

    def _refresh_progress_display(self):
        """Internal method to update the Floodgauge display."""
        combined_text = f"{self._progress_status} - {self._progress_value:.1f}%"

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

    def show_images(self, image_path1, image_path2, similarity_score):
        """
        Displays two images side by side with similarity score.

        Args:
            image_path1: Path to first image
            image_path2: Path to second image
            similarity_score: Similarity score in percentage

        Returns:
            Path of selected image to archive, or None if skipped
        """
        self.current_image_path1 = image_path1
        self.current_image_path2 = image_path2

        try:
            img1 = Image.open(image_path1)
            img2 = Image.open(image_path2)
        except Exception as e:
            notifier.error("Error opening images", exception=e)
            return None

        # Get frame dimensions
        frame_width = self.image_frame.winfo_width() // 2 - 20
        frame_height = self.image_frame.winfo_height() - 60

        # Resize images
        img1.thumbnail((frame_width, frame_height), Image.LANCZOS)
        img2.thumbnail((frame_width, frame_height), Image.LANCZOS)

        self.img1_tk = ImageTk.PhotoImage(img1)
        self.img2_tk = ImageTk.PhotoImage(img2)

        self.image_label1.config(image=self.img1_tk)
        self.image_label2.config(image=self.img2_tk)

        # Update labels
        self.image_name_label1.config(text=os.path.basename(image_path1))
        self.image_name_label2.config(text=os.path.basename(image_path2))
        self.info_label.config(
            text=f"Similarity Score: {similarity_score:.2f}%")

        # Display buttons
        self.archive_button1.grid()
        self.archive_button2.grid()
        self.skip_button.grid()
        self.metadata_button1.grid()
        self.metadata_button2.grid()
        self.open_button.grid()

        self.choice_var = BooleanVar()
        self.winfo_toplevel().wait_variable(self.choice_var)

        return self.choice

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

    def on_show(self):
        """Called when the frame is displayed."""
        # Restore folder path if available
        if self.controller.image_folder:
            self.folder_path_label.config(
                text=f"Folder selected: {self.controller.image_folder}"
            )
            self.start_button.config(state='normal')
