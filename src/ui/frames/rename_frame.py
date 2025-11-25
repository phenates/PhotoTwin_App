#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rename Frame

Frame for batch renaming images by date.
"""

import os
from datetime import datetime
from tkinter import END, filedialog

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.tooltip import ToolTip

from src.core.image_renamer import ImageRenamer
from src.utils.app_notifier import notifier


class RenameFrame(ttk.Frame):
    """
    Frame for batch renaming images.

    Responsibilities:
    - UI for folder selection
    - Rename pattern configuration
    - Preview and execution
    """

    def __init__(self, parent, controller):
        """
        Initialize the rename frame.

        Args:
            parent: Parent widget
            controller: Application controller
        """
        super().__init__(parent)
        self.controller = controller

        # Font size for classic tkinter widget not configured via style
        self.font_size = controller.settings.font_size

        # Configure grid
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=0)  # Controls: fixed
        self.rowconfigure(2, weight=1)  # Results: expandable

        self._setup_ui()

    def _setup_ui(self):
        """Sets up the UI components."""
        # Row 1: Top controls
        self._setup_controls()

        # Row 2: Results interface
        self._setup_results_interface()

    def _setup_controls(self):
        """Creates top controls for rename tab."""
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
        section = ttk.Labelframe(parent, text=" Root Folder: ")
        section.grid(row=row, column=column, padx=5, pady=5, sticky='nsew')
        section.columnconfigure(1, weight=1)

        # Button
        select_btn = ttk.Button(
            section,
            text="Select Root Folder",
            bootstyle="primary",
            command=self.select_folder
        )
        ToolTip(
            select_btn,
            text="Select the root folder containing images to rename (searches recursively)",
            bootstyle="info"
        )
        select_btn.grid(row=1, column=1, pady=5, padx=5, sticky='w')

        # Path label
        self.folder_path_label = ttk.Label(
            section,
            text="No folder selected",
            wraplength=450
        )
        self.folder_path_label.grid(
            row=2, column=1, padx=5, pady=(0, 5), sticky='w')

        # Stats container (initially hidden)
        self.stats_frame = ttk.Frame(section)
        self.stats_frame.grid(row=3, column=1, padx=5, pady=(0, 5), sticky='w')
        self.stats_frame.grid_remove()  # Hide initially

        # Stats labels (using icons + text in columns)
        self.subfolders_label = ttk.Label(
            self.stats_frame,
            text="📁 Subfolders: 0"
        )
        self.subfolders_label.grid(row=1, column=1, padx=(0, 10), sticky='w')

        self.images_label = ttk.Label(
            self.stats_frame,
            text="🖼️ Images: 0"
        )
        self.images_label.grid(row=1, column=2, padx=(0, 10), sticky='w')

    def _setup_parameters_section(self, parent, row, column):
        """Creates parameters and actions section."""
        section = ttk.Labelframe(parent, text=" Parameters & Actions ")
        section.grid(row=row, column=column, padx=5, pady=5, sticky='nsew')

        # Configure internal grid
        section.columnconfigure(1, weight=1)
        section.columnconfigure(2, weight=1)
        section.columnconfigure(3, weight=1)
        section.columnconfigure(4, weight=1)

        # Suffix (Row 1, Col 1&2)
        ttk.Label(section, text="Suffix (optional):").grid(
            row=1, column=1, padx=5, pady=5, sticky='e'
        )
        self.rename_suffix = ttk.Entry(section)
        self.rename_suffix.grid(row=1, column=2, padx=5, pady=5, sticky='we')
        self.rename_suffix.bind('<KeyRelease>', self._update_example)
        ToolTip(
            self.rename_suffix,
            text="Optional text to append after the date\n• Example: \"vacation\" → 2025-01-15_14-30_vacation.jpg\n• Leave empty for date-only naming\n• Special characters will be replaced by underscores",
            bootstyle="info"
        )

        # Example (Row 1, Col 3)
        example_time = datetime.now().strftime('%Y-%m-%d_%H-%M')
        self.example_label = ttk.Label(
            section,
            text=f"Example: IMG_1234.jpg -> {example_time}.jpg",
            justify="center"
        )
        self.example_label.grid(row=1, column=3, sticky='e')

        # Button (Row 2, Col 2-3)
        self.execute_rename_button = ttk.Button(
            section,
            text="Rename Images",
            bootstyle="success",
            command=self._execute_rename
        )
        ToolTip(
            self.execute_rename_button,
            text="Rename all images in the selected folder by date\n• Format: YYYY-MM-DD_HH-MM[_suffix].extension\n• Uses EXIF shooting date (or file modification date)\n• Original files will be renamed (not copied)\n• Operation cannot be undone automatically",
            bootstyle="warning"
        )
        self.execute_rename_button.grid(row=2, column=2, padx=5, pady=5)

    def _setup_results_interface(self):
        """Creates the results interface panel."""
        interface_frame = ttk.Frame(self)
        interface_frame.grid(row=2, column=1, padx=5, pady=5, sticky='nsew')

        # Configure grid
        interface_frame.columnconfigure(1, weight=1)
        interface_frame.rowconfigure(5, weight=1)  # Results area expandable

        # Row 1: Explanation
        explanation_frame = ttk.Labelframe(
            interface_frame,
            text=" Functionality ",
            padding=10
        )
        explanation_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        explanation_text = """This feature automatically renames your images using their shooting date.

• The new name will be in the format: YYYY-MM-DD_HH-MM
• If a suffix is specified, it will be added after the date
• If multiple images have the same date, a number will be appended
• The date is extracted from EXIF metadata or, if not available, from the file's modification date"""

        ttk.Label(
            explanation_frame,
            text=explanation_text,
            wraplength=700,
            justify="left"
        ).pack(fill="x", pady=5)

        # Row 5: Results area (expandable)
        results_frame = ttk.Labelframe(
            interface_frame,
            text=" Results ",
            padding=5
        )
        results_frame.grid(row=5, column=1, sticky='nsew', padx=5, pady=5)
        results_frame.columnconfigure(1, weight=1)
        results_frame.rowconfigure(1, weight=1)

        self.rename_results_text = ttk.Text(
            results_frame,
            wrap="word",
            height=12,
            font=("Consolas", self.font_size)
        )
        self.rename_results_text.grid(row=1, column=1, sticky='nsew')

        # Add scrollbar
        results_scrollbar = ttk.Scrollbar(
            results_frame,
            command=self.rename_results_text.yview
        )
        results_scrollbar.grid(row=1, column=2, sticky='ns')
        self.rename_results_text.config(yscrollcommand=results_scrollbar.set)

    def _update_example(self, event=None):
        """Updates the rename example with the current suffix."""
        example_time = datetime.now().strftime('%Y-%m-%d_%H-%M')
        suffix = self.rename_suffix.get().strip()

        if suffix:
            new_name = f"{example_time}_{suffix}"
        else:
            new_name = f"{example_time}"

        self.example_label.config(
            text=f"Example: IMG_1234.jpg -> {new_name}.jpg"
        )

    def _execute_rename(self):
        """Executes the rename operation on images in the selected folder."""
        folder = self.controller.image_folder
        suffix = self.rename_suffix.get().strip()

        if not folder:
            notifier.error("Please select a source folder", show_dialog=True)
            return

        if not os.path.exists(folder):
            notifier.error("The selected folder does not exist",
                           show_dialog=True)
            return

        # Rename images
        results = ImageRenamer._rename_images_in_folder(folder, suffix)

        # Display results
        self.rename_results_text.delete(1.0, END)
        success_count = sum(1 for _, success, _ in results if success)
        self.rename_results_text.insert(
            END,
            f"Renaming completed. {success_count}/{len(results)} images renamed successfully.\n\n"
        )

        for old_name, success, message in results:
            status = "✅" if success else "❌"
            self.rename_results_text.insert(
                END, f"{status} {old_name}\t -> {message}\n")

        self.rename_results_text.see(END)

    def select_folder(self):
        """Opens dialog to select folder containing images and displays stats."""
        try:
            initial_dir = self.controller.image_folder if self.controller.image_folder else None
            self.controller.image_folder = filedialog.askdirectory(
                initialdir=initial_dir)
            if self.controller.image_folder:
                # Update path label
                self.folder_path_label.config(
                    text=f"📂 {self.controller.image_folder}"
                )

                # Calculate and display folder statistics
                self._update_folder_stats()
        except Exception as e:
            notifier.error("Failed to select folder", exception=e)

    def _update_folder_stats(self):
        """Calculate and display folder statistics (subfolders and images count)."""
        try:
            from src.config.constants import SUPPORTED_IMAGE_FORMATS

            subfolders = set()
            images_count = 0

            for root, dirs, files in os.walk(self.controller.image_folder):
                # Skip archive folders
                dirs[:] = [d for d in dirs if d != '_archive_twins']

                # Count subdirectories
                for d in dirs:
                    subfolders.add(os.path.join(root, d))

                # Count images
                for f in files:
                    if f.lower().endswith(SUPPORTED_IMAGE_FORMATS):
                        images_count += 1

            # Update stats labels
            self.subfolders_label.config(
                text=f"📁 Subfolders: {len(subfolders)}"
            )
            self.images_label.config(
                text=f"🖼️ Images: {images_count}"
            )

            # Show stats frame
            self.stats_frame.grid()

        except Exception as e:
            notifier.error("Failed to calculate folder statistics", exception=e)

    def on_show(self):
        """Called when the frame is displayed."""
        # Restore folder path and stats if available
        if self.controller.image_folder:
            self.folder_path_label.config(
                text=f"📂 {self.controller.image_folder}"
            )
            self._update_folder_stats()
