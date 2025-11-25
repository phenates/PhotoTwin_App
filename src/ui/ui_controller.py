#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI Controller for PhotoTwin Application

Orchestrates the main window and UI components.
"""

from src.ui.components import FrameManager, LogManager, TopButtonBarManager
from src.ui.frames import (RenameFrame, SettingsFrame, SimilarityFrame,
                           WelcomeFrame)


class UIController:
    """
    Main UI controller for PhotoTwin application.

    Responsibilities:
    - Create and configure main window
    - Coordinate TopButtonBar, FrameManager, LogManager
    - Handle navigation events
    - Interface with business controller (PhotoTwinController)
    """

    def __init__(self, app_window, controller, settings=None):
        """
        Initialize the UI controller.

        Args:
            app_window: The main window (Tk)
            controller: Application controller (PhotoTwinController)
            settings: User settings (SettingsManager)
        """
        self.app_window = app_window
        self.controller = controller
        self.settings = settings
        self._is_closing = False

        # UI components
        self.button_bar = None
        self.frame_manager = None
        self.log_manager = None

        # Track frames that need log widget
        self.frames_with_log = ['similarity', 'rename']

        # Configure global styles
        self._configure_global_styles()

    def _configure_global_styles(self):
        """
        Configures global styles for the application.

        This allows centralized control over:
        - Font sizes (configurable from settings)
        - Labelframe default bootstyle
        - Other global UI preferences
        """
        style = self.app_window.style

        # Get font size from settings (default: 10)
        base_font_size = getattr(
            self.settings, 'font_size', 10) if self.settings else 10

        # Define font tuple
        base_font = ('Helvetica', base_font_size)

        # Configure global font sizes
        # Default fonts for various widget types
        style.configure('TLabel', font=base_font)
        style.configure('TButton', font=base_font)
        style.configure('TEntry', font=base_font)
        style.configure('TCheckbutton', font=base_font)

        # CRITICAL FIX for TEntry:
        # ttkbootstrap doesn't respect font configurations for Entry widgets
        # We need to use tkinter's option_add to set default fonts globally
        self.app_window.option_add('*TEntry*Font', base_font)
        self.app_window.option_add('*Entry.font', base_font)

        # Also configure Entry bootstyle variants used by ttkbootstrap
        bootstyles = [
            'primary', 'secondary', 'success', 'info',
            'warning', 'danger', 'light', 'dark'
        ]

        # Configure Entry variants
        for bootstyle in bootstyles:
            style.configure(f'{bootstyle}.TEntry', font=base_font)

        # Note: Text widget is a classic tkinter widget, not ttk, so we can't configure it via style

        # Labelframe with default INFO bootstyle
        style.configure('TLabelframe', borderwidth=2)
        style.configure('TLabelframe.Label', font=(
            'Helvetica', base_font_size + 1, 'bold'))

        # Title fonts (for headers)
        style.configure('Title.TLabel', font=(
            'Helvetica', base_font_size + 12, 'bold'))
        style.configure('Subtitle.TLabel', font=(
            'Helvetica', base_font_size + 4, 'bold'))

    def setup_ui(self):
        """Sets up the main user interface."""
        # Configure main window grid
        self.app_window.columnconfigure(1, weight=1)
        self.app_window.rowconfigure(1, weight=0)  # Button bar: fixed
        self.app_window.rowconfigure(2, weight=1)  # Frames: expandable
        self.app_window.rowconfigure(3, weight=0)  # Log: fixed

        # Create UI components
        self._setup_button_bar()
        self._setup_frame_manager()
        self._setup_log_manager()

        # Setup keyboard shortcuts (delegate to frames that need them)
        self._setup_keyboard_shortcuts()

        # Bind window close event
        self.app_window.protocol("WM_DELETE_WINDOW", self._on_window_closing)

        # Show default frame
        self.show_frame('welcome')

    def _setup_button_bar(self):
        """Creates the top navigation button bar."""
        self.button_bar = TopButtonBarManager(
            self.app_window,
            on_button_click_callback=self.on_navigation_change,
            on_help_click_callback=self.on_help_clicked
        )

    def _setup_frame_manager(self):
        """Creates the frame manager and registers frames."""
        self.frame_manager = FrameManager(self.app_window, self.controller)

        # Register all frames
        self.frame_manager.register_frame('welcome', WelcomeFrame)
        self.frame_manager.register_frame('similarity', SimilarityFrame)
        self.frame_manager.register_frame('rename', RenameFrame)
        self.frame_manager.register_frame('settings', SettingsFrame)

        # Create all frame instances
        self.frame_manager.create_all_frames()

    def _setup_log_manager(self):
        """Creates the log manager."""
        self.log_manager = LogManager(self.app_window)
        # Setup stdout/stderr redirection
        self.log_manager.setup_stdout_redirect()

    def _setup_keyboard_shortcuts(self):
        """Sets up keyboard shortcuts for frames that need them."""
        # Similarity frame needs keyboard shortcuts
        similarity_frame = self.frame_manager.get_frame('similarity')
        if similarity_frame:
            similarity_frame.setup_keyboard_shortcuts(self.app_window)

    def on_navigation_change(self, frame_name):
        """
        Handles navigation button clicks.

        Args:
            frame_name: Name of the frame to navigate to
        """
        self.show_frame(frame_name)

    def show_frame(self, frame_name):
        """
        Shows the specified frame and updates UI accordingly.

        Args:
            frame_name: Name of the frame to show
        """
        # Show the frame
        success = self.frame_manager.show_frame(frame_name)
        if not success:
            return

        # Update button bar
        self.button_bar.set_active_button(frame_name)

        # Show/hide log widget based on frame
        if frame_name in self.frames_with_log:
            # Don't auto-show, just make it available
            pass
        else:
            # Hide log for frames that don't need it
            self.log_manager.hide()

    def on_help_clicked(self):
        """
        Handles Help button click event.
        Opens the README documentation in browser.
        """
        # Get the welcome frame which has the help method
        welcome_frame = self.frame_manager.get_frame('welcome')
        if welcome_frame and hasattr(welcome_frame, '_open_readme_in_browser'):
            welcome_frame._open_readme_in_browser()

    def get_current_frame(self):
        """
        Returns the currently displayed frame instance.

        Returns:
            Frame instance or None
        """
        return self.frame_manager.get_current_frame()

    def get_frame(self, frame_name):
        """
        Gets a specific frame instance by name.

        Args:
            frame_name: Name of the frame

        Returns:
            Frame instance or None
        """
        return self.frame_manager.get_frame(frame_name)

    def _on_window_closing(self):
        """Handles window close event."""
        self._is_closing = True

        # Save window geometry to settings
        if self.settings:
            geometry = self.app_window.geometry()
            # Parse geometry string: "widthxheight+x+y"
            size_pos = geometry.split('+')
            size = size_pos[0].split('x')
            self.settings.window_size = (int(size[0]), int(size[1]))
            if len(size_pos) == 3:
                self.settings.window_position = (
                    int(size_pos[1]), int(size_pos[2]))

        # Call controller's close handler
        if hasattr(self.controller, 'close_app'):
            self.controller.close_app()
        else:
            self.app_window.destroy()

    def set_fullscreen(self):
        """Configures the window to fullscreen mode."""
        try:
            self.app_window.state('zoomed')
            self.app_window.bind("<Escape>", self.exit_fullscreen)
        except Exception as e:
            from src.utils.app_notifier import notifier
            notifier.error("Failed to set fullscreen", exception=e)

    def exit_fullscreen(self, event=None):
        """Exits fullscreen mode."""
        try:
            self.app_window.attributes('-fullscreen', False)
        except Exception as e:
            from src.utils.app_notifier import notifier
            notifier.error("Failed to exit fullscreen", exception=e)

    def apply_font_size(self, font_size):
        """
        Applies a new font size to all UI elements.

        This method can be called from SettingsFrame when the user changes font size.

        Args:
            font_size (int): New base font size (recommended: 8-16)
        """
        # Update settings
        if self.settings:
            self.settings.font_size = font_size

        # Reconfigure styles with new font size
        self._configure_global_styles()

        # Force UI refresh
        self.app_window.update_idletasks()
