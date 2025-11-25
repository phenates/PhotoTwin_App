#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Settings Frame

Frame for application settings and preferences.
"""

from tkinter import filedialog

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.tooltip import ToolTip

from src.utils.app_notifier import notifier


class SettingsFrame(ttk.Frame):
    """
    Frame for application settings.

    Responsibilities:
    - Appearance settings (theme, font size)
    - Default paths configuration
    - Save/load preferences
    """

    # Available themes grouped by category
    DARK_THEMES = ['darkly', 'cyborg', 'superhero', 'solar']
    LIGHT_THEMES = ['flatly', 'litera', 'minty', 'pulse', 'sandstone', 'yeti']
    ALL_THEMES = DARK_THEMES + LIGHT_THEMES

    def __init__(self, parent, controller):
        """
        Initialize the settings frame.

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
        self.rowconfigure(2, weight=1)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(3, weight=0)

        self._setup_ui()

    def _setup_ui(self):
        """Sets up the UI components."""
       # Row 1: Apparence section
        self._setup_appearance_section(self)

        # Row 2: Default Path section
        # self._setup_paths_section(self)

        # Row 3: Buttons section
        self._setup_actions_section(self)

    def _setup_appearance_section(self, parent):
        """
        Creates the appearance settings section.

        Args:
            parent: Parent widget
        """
        appearance_frame = ttk.Labelframe(
            parent,
            text=" ⚙️ Appearance ",
            # bootstyle=INFO,
            padding=15
        )
        appearance_frame.grid(row=1, column=1, sticky='ew', pady=(0, 10))
        appearance_frame.columnconfigure(1, weight=1)
        appearance_frame.columnconfigure(2, weight=1)

        # Theme selection
        ttk.Label(
            appearance_frame,
            text="Theme:",
            style="Subtitle.TLabel"
        ).grid(row=1, column=1, sticky='w', pady=(0, 10), columnspan=2)

        # Dark themes section
        dark_frame = ttk.Labelframe(
            appearance_frame,
            text=" 🌙 Dark Themes ",
            padding=10
        )
        dark_frame.grid(row=2, column=1, sticky='nsew', padx=(0, 5), pady=5)

        for idx, theme in enumerate(self.DARK_THEMES):
            btn = ttk.Button(
                dark_frame,
                text=theme.capitalize(),
                bootstyle="info-outline",
                command=lambda t=theme: self._on_theme_change(t)
            )
            btn.grid(row=1, column=idx, padx=3, sticky='ew')
            ToolTip(btn, text=f"Apply {theme} theme", bootstyle="info")

        # Light themes section
        light_frame = ttk.Labelframe(
            appearance_frame,
            text=" 🔆 Light Themes ",
            # bootstyle=INFO,
            padding=10
        )
        light_frame.grid(row=2, column=2, sticky='nsew', padx=(5, 0), pady=5)

        for idx, theme in enumerate(self.LIGHT_THEMES):
            btn = ttk.Button(
                light_frame,
                text=theme.capitalize(),
                bootstyle="info-outline",
                command=lambda t=theme: self._on_theme_change(t)
            )
            btn.grid(row=1, column=idx, padx=3, sticky='ew')
            ToolTip(btn, text=f"Apply {theme} theme", bootstyle="info")

        # Current theme indicator
        self.current_theme_label = ttk.Label(
            appearance_frame,
            text=f"Current theme: {self.controller.settings.theme}"
        )
        self.current_theme_label.grid(
            row=3, column=1, columnspan=2, pady=(10, 0))

        # Font size control
        ttk.Label(
            appearance_frame,
            text="Font Size:"
        ).grid(row=4, column=1, sticky='w', pady=(20, 5), columnspan=2)

        # Font size slider
        font_size_frame = ttk.Frame(appearance_frame)
        font_size_frame.grid(row=5, column=1, columnspan=2,
                             sticky='ew', pady=(0, 5))
        font_size_frame.columnconfigure(1, weight=1)

        current_font_size = self.controller.settings.font_size if self.controller.settings else 10

        self.font_size_var = ttk.IntVar(value=current_font_size)

        font_size_slider = ttk.Scale(
            font_size_frame,
            from_=8,
            to=16,
            orient='horizontal',
            variable=self.font_size_var,
            command=self._on_font_size_change
        )
        font_size_slider.grid(row=1, column=1, sticky='ew', padx=(0, 10))

        self.font_size_label = ttk.Label(
            font_size_frame,
            text=f"{current_font_size}pt",
            width=6
        )
        self.font_size_label.grid(row=1, column=2)

        ToolTip(
            font_size_slider,
            text="Adjust the base font size for all UI elements (8-16pt)\nChanges apply immediately",
            bootstyle="info"
        )

    def _setup_paths_section(self, parent):
        """
        Creates the default paths settings section.

        Args:
            parent: Parent widget
        """
        paths_frame = ttk.Labelframe(
            parent,
            text=" 📁 Default Paths ",
            # bootstyle=INFO,
            padding=15
        )
        paths_frame.grid(row=2, column=1, sticky='ew', pady=(0, 10))
        paths_frame.columnconfigure(2, weight=1)

        # Default folder path
        ttk.Label(
            paths_frame,
            text="Default Image Folder:"
        ).grid(row=1, column=1, sticky='w', padx=(0, 10))

        self.default_folder_label = ttk.Label(
            paths_frame,
            text=self.controller.settings.last_folder or "Not set",
            wraplength=800,
            relief="sunken",
            padding=5
        )
        self.default_folder_label.grid(
            row=1, column=2, sticky='ew', padx=(0, 10))

        change_folder_btn = ttk.Button(
            paths_frame,
            text="Change",
            bootstyle="primary-outline",
            command=self._change_default_folder
        )
        change_folder_btn.grid(row=1, column=3)
        ToolTip(
            change_folder_btn,
            text="Select a default folder for images\nThis folder will be used as the initial directory when browsing",
            bootstyle="info"
        )

    def _setup_actions_section(self, parent):
        """
        Creates the actions section (save, reset).

        Args:
            parent: Parent widget
        """
        actions_frame = ttk.Frame(parent)
        actions_frame.grid(row=3, column=1, sticky='ew', pady=(10, 0))
        actions_frame.columnconfigure(1, weight=1)
        actions_frame.columnconfigure(2, weight=1)

        # Save button
        save_btn = ttk.Button(
            actions_frame,
            text="💾 Save Settings",
            bootstyle="success",
            command=self._on_save_settings
        )
        save_btn.grid(row=1, column=1, padx=(0, 5), sticky='ew')
        ToolTip(
            save_btn,
            text="Save current settings to disk\nSettings are automatically loaded on next startup",
            bootstyle="info"
        )

        # Reset button
        reset_btn = ttk.Button(
            actions_frame,
            text="🔄 Reset to Defaults",
            bootstyle="danger-outline",
            command=self._on_reset_settings
        )
        reset_btn.grid(row=1, column=2, padx=(5, 0), sticky='ew')
        ToolTip(
            reset_btn,
            text="Reset all settings to default values\nThis will also save the defaults to disk",
            bootstyle="warning"
        )

    def _on_theme_change(self, theme_name):
        """
        Handles theme change event.

        Args:
            theme_name: Name of the theme to apply
        """
        try:
            # Apply theme to window
            window = self.winfo_toplevel()
            window.style.theme_use(theme_name)

            # Update settings
            self.controller.settings.theme = theme_name

            # Update current theme label
            self.current_theme_label.config(
                text=f"Current theme: {theme_name}"
            )

            notifier.info(f"Theme changed to '{theme_name}'")
        except Exception as e:
            notifier.error(
                f"Failed to apply theme '{theme_name}'", exception=e)

    def _on_font_size_change(self, value):
        """
        Handles font size change event.

        Args:
            value: New font size value (as string from slider)
        """
        try:
            font_size = int(float(value))

            # Update label
            self.font_size_label.config(text=f"{font_size}pt")

            # Apply font size globally via UIController
            ui_controller = self.controller.ui_controller
            if ui_controller:
                ui_controller.apply_font_size(font_size)
                notifier.info(f"Font size changed to {font_size}pt")
        except Exception as e:
            notifier.error("Failed to apply font size", exception=e)

    def _change_default_folder(self):
        """Opens dialog to change default folder."""
        try:
            initial_dir = self.controller.settings.last_folder or None
            folder = filedialog.askdirectory(
                title="Select Default Image Folder",
                initialdir=initial_dir
            )

            if folder:
                self.controller.settings.last_folder = folder
                self.default_folder_label.config(text=folder)
                notifier.info(f"Default folder updated to: {folder}")
        except Exception as e:
            notifier.error("Failed to change default folder", exception=e)

    def _on_save_settings(self):
        """Saves current settings to disk."""
        try:
            # Validate settings
            self.controller.settings.validate()

            # Save to disk
            if self.controller.settings.save():
                from ttkbootstrap.dialogs import Messagebox
                Messagebox.show_info(
                    message="Settings saved successfully!\n\nPlease restart the application for all changes to take effect\n(especially theme and font size).",
                    title="Settings Saved",
                    parent=self.winfo_toplevel()
                )
            else:
                notifier.error("Failed to save settings", show_dialog=True)
        except Exception as e:
            notifier.error("Error saving settings",
                           exception=e, show_dialog=True)

    def _on_reset_settings(self):
        """Resets settings to defaults."""
        try:
            # Confirm with user
            from ttkbootstrap.dialogs import Messagebox
            result = Messagebox.yesno(
                message="Are you sure you want to reset all settings to defaults?\nThis will also save the defaults to disk.",
                title="Reset Settings",
                parent=self.winfo_toplevel()
            )

            if result == "Yes":
                # Reset to defaults
                self.controller.settings.reset_to_defaults()

                # Apply default theme
                window = self.winfo_toplevel()
                window.style.theme_use(self.controller.settings.theme)

                # Save to disk
                self.controller.settings.save()

                # Update UI
                self.current_theme_label.config(
                    text=f"Current theme: {self.controller.settings.theme}"
                )
                self.default_folder_label.config(
                    text=self.controller.settings.last_folder or "Not set"
                )

                notifier.info("Settings reset to defaults", show_dialog=True)
        except Exception as e:
            notifier.error("Error resetting settings",
                           exception=e, show_dialog=True)

    def on_show(self):
        """Called when the frame is displayed."""
        # Update current theme display
        self.current_theme_label.config(
            text=f"Current theme: {self.controller.settings.theme}"
        )
        # Update default folder display
        self.default_folder_label.config(
            text=self.controller.settings.last_folder or "Not set"
        )
