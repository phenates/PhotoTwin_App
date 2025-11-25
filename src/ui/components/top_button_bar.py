#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Top Button Bar Manager

Manages the navigation button bar at the top of the application.
"""

import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class TopButtonBarManager:
    """
    Manages the top navigation button bar.

    Responsibilities:
    - Create navigation buttons with icons and text
    - Manage active/inactive button states
    - Handle button click events and notify parent
    """

    def __init__(self, parent, on_button_click_callback, on_help_click_callback=None):
        """
        Initialize the top button bar.

        Args:
            parent: Parent widget
            on_button_click_callback: Callback function when a button is clicked
                                     Signature: callback(frame_name: str)
            on_help_click_callback: Callback function when Help button is clicked
                                   Signature: callback()
        """
        self.parent = parent
        self.on_button_click = on_button_click_callback
        self.on_help_click_external = on_help_click_callback
        self.buttons = {}
        self.active_button = None

        self._create_button_bar()

    def _create_button_bar(self):
        """Creates the button bar container and buttons."""
        # Container frame for button bar
        self.button_bar_frame = ttk.Frame(self.parent)
        self.button_bar_frame.grid(row=1, column=1, sticky='ew', padx=10, pady=(10, 5))

        # Configure grid: left spacer, center buttons, right spacer
        self.button_bar_frame.columnconfigure(1, weight=1)  # Left spacer
        self.button_bar_frame.columnconfigure(2, weight=0)  # Center buttons
        self.button_bar_frame.columnconfigure(3, weight=1)  # Right spacer
        self.button_bar_frame.columnconfigure(4, weight=0)  # Help button

        # Create buttons container (centered)
        buttons_container = ttk.Frame(self.button_bar_frame)
        buttons_container.grid(row=1, column=2)

        # Define navigation buttons (name, icon, text)
        button_configs = [
            ("welcome", "🏠", "Home"),
            ("similarity", "🔍", "Similarity"),
            ("rename", "✏️", "Rename"),
            ("settings", "⚙️", "Settings")
        ]

        # Create navigation buttons
        for idx, (name, icon, text) in enumerate(button_configs):
            btn = self._create_button(buttons_container, name, icon, text)
            btn.grid(row=1, column=idx+1, padx=5, pady=5)
            self.buttons[name] = btn

        # Create Help button on the right (separate from navigation)
        self.help_button = ttk.Button(
            self.button_bar_frame,
            text="📖 Help",
            bootstyle="info-outline",
            width=12,
            command=self._on_help_clicked
        )
        self.help_button.grid(row=1, column=4, padx=(5, 0), pady=5)

        # Set first button as active by default
        self.set_active_button("welcome")

    def _create_button(self, parent, name, icon, text):
        """
        Creates a single navigation button.

        Args:
            parent: Parent widget
            name: Internal name for the button
            icon: Icon/emoji to display
            text: Button text

        Returns:
            The created button widget
        """
        button_text = f"{icon} {text}"
        btn = ttk.Button(
            parent,
            text=button_text,
            bootstyle="primary-outline",
            width=15,
            command=lambda: self._on_button_clicked(name)
        )
        return btn

    def _on_button_clicked(self, button_name):
        """
        Handles button click event.

        Args:
            button_name: Name of the clicked button
        """
        self.set_active_button(button_name)
        self.on_button_click(button_name)

    def set_active_button(self, button_name):
        """
        Sets the active button and updates visual states.

        Args:
            button_name: Name of the button to set as active
        """
        if button_name not in self.buttons:
            return

        # Unhighlight all buttons
        for name, btn in self.buttons.items():
            if name == button_name:
                btn.configure(bootstyle="primary")
            else:
                btn.configure(bootstyle="primary-outline")

        self.active_button = button_name

    def get_active_button(self):
        """
        Returns the name of the currently active button.

        Returns:
            str: Name of the active button
        """
        return self.active_button

    def _on_help_clicked(self):
        """Handles Help button click event."""
        if self.on_help_click_external:
            self.on_help_click_external()
