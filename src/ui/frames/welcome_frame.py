#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Welcome Frame

Dashboard and help/description frame for the PhotoTwin application.
"""

import ttkbootstrap as ttk
from ttkbootstrap.constants import *

from src.config.constants import VERSION


class WelcomeFrame(ttk.Frame):
    """
    Welcome frame with dashboard and help sections.

    Responsibilities:
    - Display application dashboard
    - Show help and feature descriptions
    - Provide quick access to main features
    """

    def __init__(self, parent, controller):
        """
        Initialize the welcome frame.

        Args:
            parent: Parent widget
            controller: Application controller
        """
        super().__init__(parent)
        self.controller = controller

        # Font size for classic tkinter widget not configured via style
        self.font_size = controller.settings.font_size

        # Configure grid and padding
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=0)  # Dashboard: fixed
        self.rowconfigure(2, weight=1)  # Help: expandable
        self.configure(padding=20)

        self._setup_ui()

    def _setup_ui(self):
        """Sets up the UI components."""
        # Row 1: Dashboard section
        self._setup_dashboard_section(self)

        # Row 2: Help section
        self._setup_help_section(self)

    def _setup_dashboard_section(self, parent):
        """
        Creates the dashboard section.

        Args:
            parent: Parent widget
        """
        dashboard_frame = ttk.Labelframe(
            parent,
            text=" 📊 Dashboard ",
            padding=15
        )
        dashboard_frame.grid(row=1, column=1, sticky='ew', pady=(0, 10))
        dashboard_frame.columnconfigure(1, weight=1)
        dashboard_frame.columnconfigure(2, weight=1)
        dashboard_frame.columnconfigure(3, weight=1)

        # Welcome title
        # app_version = self.controller.settings.version if self.controller.settings else "v..."
        title_label = ttk.Label(
            dashboard_frame,
            text=f"! Welcome to PhotoTwin {VERSION} !",
            style="Title.TLabel"
        )
        title_label.grid(row=1, column=1, columnspan=3, pady=(0, 15))

        # Stats cards (placeholders for future implementation)
        self._create_stat_card(
            dashboard_frame,
            row=2, column=1,
            title="Images Analyzed",
            value="0",
            icon="📷"
        )

        self._create_stat_card(
            dashboard_frame,
            row=2, column=2,
            title="Duplicates Found",
            value="0",
            icon="🔍"
        )

        self._create_stat_card(
            dashboard_frame,
            row=2, column=3,
            title="Images Renamed",
            value="0",
            icon="✏️"
        )

    def _create_stat_card(self, parent, row, column, title, value, icon):
        """
        Creates a statistics card.

        Args:
            parent: Parent widget
            row: Grid row
            column: Grid column
            title: Card title
            value: Statistical value
            icon: Icon/emoji
        """
        card = ttk.Frame(parent, relief="raised", borderwidth=1)
        card.grid(row=row, column=column, padx=10, pady=5, sticky='nsew')

        # Icon
        icon_label = ttk.Label(
            card,
            text=icon,
            style="Title.TLabel"
        )
        icon_label.pack(pady=(10, 5))

        # Value
        value_label = ttk.Label(
            card,
            text=value,
            style="Subtitle.TLabel"
        )
        value_label.pack()

        # Title
        title_label = ttk.Label(
            card,
            text=title
        )
        title_label.pack(pady=(5, 10))

    def _setup_help_section(self, parent):
        """
        Creates the help/description section.

        Args:
            parent: Parent widget
        """
        help_frame = ttk.Labelframe(
            parent,
            text=" 📖 Features & Help ",
            padding=15
        )
        help_frame.grid(row=2, column=1, sticky='nsew')
        help_frame.rowconfigure(1, weight=1)
        help_frame.columnconfigure(1, weight=1)

        # Features description
        features_text = """
PhotoTwin is a powerful image management tool with the following features:

🔍 Similarity Detection
• Find duplicate or similar images in your photo collection
• Advanced perceptual hashing algorithm for accurate detection
• Adjustable similarity threshold and hash resolution
• K-d Tree optimization for large datasets (>100 images)
• Interactive review interface to compare and archive duplicates

✏️ Batch Rename
• Automatically rename images using EXIF date/time metadata
• Format: YYYY-MM-DD_HH-MM[_suffix].extension
• Fallback to file modification date if EXIF data is unavailable
• Preview changes before applying
• Handle duplicate timestamps intelligently

⚙️ Settings
• Customize application theme (light/dark modes)
• Set default folder paths
• Adjust UI preferences (coming soon: font size, language)
• All settings are automatically saved

💡 Getting Started
1. Select a folder containing images using the "Select Folder" button
2. Choose a feature from the top navigation bar:
   • Similarity: Find and manage duplicate images
   • Rename: Batch rename images by date
   • Settings: Customize your experience
3. Follow the on-screen instructions for each feature
        """

        # Text widget with scrollbar
        text_widget = ttk.Text(
            help_frame,
            wrap='word',
            height=20,
            font=("Helvetica", self.font_size)
        )
        text_widget.grid(row=1, column=1, sticky='nsew')
        text_widget.insert('1.0', features_text.strip())
        text_widget.config(state='disabled')

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            help_frame,
            command=text_widget.yview
        )
        scrollbar.grid(row=1, column=2, sticky='ns')
        text_widget.config(yscrollcommand=scrollbar.set)

    def on_show(self):
        """Called when the frame is displayed."""
        # Update dashboard stats if needed
        self.update_stats()

    def update_stats(self):
        """Updates dashboard statistics (placeholder for future implementation)."""
        # TODO: Implement statistics tracking
        pass
