#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Folder Selection Section

Reusable UI component for selecting a root folder with recursive statistics display.
"""

import os
from tkinter import filedialog

import ttkbootstrap as ttk
from ttkbootstrap.tooltip import ToolTip

from src.config.constants import ARCHIVE_FOLDER_NAME, SUPPORTED_IMAGE_FORMATS
from src.utils.app_notifier import notifier


class FolderSelectionSection:
    """
    Reusable folder selection section with statistics display.

    This component provides:
    - Folder selection button
    - Path display label
    - Recursive folder statistics (subfolders count, images count)

    Usage:
        section = FolderSelectionSection(
            parent=controls_frame,
            app_controller=self.app_controller,
            on_folder_selected=self._on_folder_selected  # Optional callback
        )
        section.create(row=1, column=1)
    """

    def __init__(self, parent, app_controller, on_folder_selected=None, process_controller=None):
        """
        Initialize the folder selection section.

        Args:
            parent: Parent widget (ttk.Frame)
            app_controller: Main application controller
            on_folder_selected: Optional callback function called after folder selection
            process_controller: Optional process controller for optimized stats calculation
        """
        self.parent = parent
        self.app_controller = app_controller
        self.on_folder_selected = on_folder_selected
        self.process_controller = process_controller

        # Widgets (initialized in create())
        self.section = None
        self.folder_path_label = None
        self.stats_frame = None
        self.subfolders_label = None
        self.images_label = None

    def create(self, row, column):
        """
        Create and display the folder selection section.

        Args:
            row: Grid row position
            column: Grid column position

        Returns:
            ttk.Labelframe: The created section widget
        """
        self.section = ttk.Labelframe(self.parent, text=" Root Folder: ")
        self.section.grid(row=row, column=column,
                          padx=5, pady=5, sticky='nsew')
        self.section.columnconfigure(1, weight=1)

        # Button
        select_btn = ttk.Button(
            self.section,
            text="Select Root Folder",
            bootstyle="primary",
            command=self._select_folder
        )
        ToolTip(
            select_btn,
            text="Select the root folder containing images (searches recursively)",
            bootstyle="info"
        )
        select_btn.grid(row=1, column=1, pady=5, padx=5)

        # Path label
        self.folder_path_label = ttk.Label(
            self.section,
            text="No folder selected",
            wraplength=450
        )
        self.folder_path_label.grid(
            row=2, column=1, padx=5, pady=(0, 5))

        # Stats container (initially hidden)
        self.stats_frame = ttk.Frame(self.section)
        self.stats_frame.grid(row=3, column=1, padx=5, pady=(0, 5))
        self.stats_frame.grid_remove()  # Hide initially

        # Stats labels (using icons + text in columns)
        self.subfolders_label = ttk.Label(
            self.stats_frame,
            text="📁 Subfolders: 0"
        )
        self.subfolders_label.grid(row=1, column=1, padx=(10, 10))

        self.images_label = ttk.Label(
            self.stats_frame,
            text="📷 Images: 0"
        )
        self.images_label.grid(row=1, column=2, padx=(10, 10))

        return self.section

    def _select_folder(self):
        """Opens dialog to select folder containing images and displays stats."""
        try:
            initial_dir = self.app_controller.image_folder if self.app_controller.image_folder else None
            selected_folder = filedialog.askdirectory(initialdir=initial_dir)

            if selected_folder:
                self.app_controller.image_folder = selected_folder

                # Update path label
                self.folder_path_label.config(
                    text=f"📂 {selected_folder}"
                )

                # Calculate and display folder statistics
                self.update_stats()

                # Call optional callback
                if self.on_folder_selected:
                    self.on_folder_selected(selected_folder)

        except Exception as e:
            notifier.error("Failed to select folder", exception=e)

    def update_stats(self):
        """Calculate and display folder statistics (subfolders and images count)."""
        try:
            # Use process_controller if available, otherwise calculate directly
            if self.process_controller and hasattr(self.process_controller, 'get_folder_stats'):
                stats = self.process_controller.get_folder_stats()
            else:
                stats = self._calculate_stats_directly()

            # Update stats labels
            self.subfolders_label.config(
                text=f"📁 Subfolders: {stats['subfolders_count']}"
            )
            self.images_label.config(
                text=f"📷 Images: {stats['images_count']}"
            )

            # Show stats frame
            self.stats_frame.grid()

        except Exception as e:
            notifier.error(
                "Failed to calculate folder statistics", exception=e)

    def _calculate_stats_directly(self):
        """
        Calculate folder statistics directly without process controller.

        Returns:
            dict: Statistics with 'subfolders_count' and 'images_count'
        """
        subfolders = set()
        images_count = 0

        for root, dirs, files in os.walk(self.app_controller.image_folder):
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

    def restore_folder_display(self):
        """Restore folder path and stats display if a folder is already selected."""
        if self.app_controller.image_folder:
            self.folder_path_label.config(
                text=f"📂 {self.app_controller.image_folder}"
            )
            self.update_stats()

    def get_selected_folder(self):
        """
        Get the currently selected folder path.

        Returns:
            str: Path to the selected folder, or None if no folder is selected
        """
        return self.app_controller.image_folder
