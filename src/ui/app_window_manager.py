#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main Window UI Manager for PhotoTwin Application

Manages the main window UI components and user interactions.
"""

import os
import subprocess
import sys
from datetime import datetime
from tkinter import END, BooleanVar, Menu, filedialog, font

import markdown
import ttkbootstrap as ttk
from PIL import Image, ImageTk
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from ttkbootstrap.tooltip import ToolTip
from ttkbootstrap.validation import *

from src.core.image_renamer import ImageRenamer
from src.utils.metadata_viewer import MetadataViewer
from src.utils.app_notifier import notifier


class UIManager:
    """
    Class for managing the user interface.
    """

    def __init__(self, app_window, app, settings=None):
        """
        Initializes the UI manager.

        Args:
            app_window (Tk): The main window of the application.
            app (PhotoTwinApp): The main application instance.
            settings (SettingsManager): User settings to restore UI state.
        """
        self.app_window = app_window
        self.app = app
        self.settings = settings
        self.current_image_path1 = ""
        self.current_image_path2 = ""
        self.choice = None
        self._resize_after_id = None  # Track scheduled resize callback
        self._is_closing = False  # Flag to prevent callbacks during shutdown
        # Initialize current_theme from settings if available, otherwise use default
        self.current_theme = settings.theme if settings else "darkly"

        # LSH optimization setting
        self.use_lsh_var = BooleanVar(value=False)

    def setup_app_window_manager(self):
        """
        Sets up the user interface of the application.

        Layout structure (Grid-based with weights, 1-indexed):
        ┌─────────────────────────────────────────────────────────┐
        │ Row 1: Notebook with Tabs (weight=1, expandable)        │
        │   ├─ Tab 1: Similarity Search                           │
        │   └─ Tab 2: Rename Images                               │
        ├─────────────────────────────────────────────────────────┤
        │ Row 2: Log Section (weight=0, fixed height)             │
        └─────────────────────────────────────────────────────────┘

        Grid numbering starts at 1 (not 0) for better readability:
        - Rows: 1, 2, 3, 4, 5, ...
        - Columns: 1, 2, 3, 4, ...
        """
        # Configure app_window window grid weights
        self.app_window.columnconfigure(1, weight=1)
        self.app_window.rowconfigure(1, weight=1)  # Content: expandable
        self.app_window.rowconfigure(2, weight=0)  # Logs: fixed height

        # Setup menubar
        self._setup_menubar()

        # Main container with grid layout
        main_container = ttk.Frame(self.app_window)
        main_container.grid(row=1, column=1, padx=10, pady=10, sticky='nsew')

        # Configure main container grid weights
        main_container.columnconfigure(1, weight=1)
        main_container.rowconfigure(1, weight=1)  # Notebook: expandable
        main_container.rowconfigure(2, weight=0)  # Log section: fixed height

        # Row 1: Notebook with tabs (expandable)
        self._setup_notebook(main_container)

        # Row 2: Log section (fixed height)
        self._setup_log_section(main_container)

        # Restore settings if available
        self._restore_settings()

        # Bind resize event for responsive image display
        self.app_window.bind('<Configure>', self._on_window_resize)

        # Bind cleanup on window close
        self.app_window.protocol(
            "WM_DELETE_WINDOW", self._on_app_window_closing)

    # ═══════════════════════════════════════════════════════════
    # MENUBAR SECTION
    # ═══════════════════════════════════════════════════════════

    def _setup_menubar(self):
        """
        Creates the application menubar with File and Theme menus.
        """
        menubar = Menu(self.app_window)
        self.app_window.config(menu=menubar)

        # File menu
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Select Folder",
                              command=self.select_folder)
        file_menu.add_separator()
        file_menu.add_command(
            label="Exit", command=self._on_app_window_closing)

        # Theme menu
        theme_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Theme", menu=theme_menu)

        # Dark themes submenu
        dark_themes_menu = Menu(theme_menu, tearoff=0)
        theme_menu.add_cascade(label="Dark Themes", menu=dark_themes_menu)
        dark_themes_menu.add_command(
            label="Darkly", command=lambda: self._apply_theme("darkly"))
        dark_themes_menu.add_command(
            label="Cyborg", command=lambda: self._apply_theme("cyborg"))
        dark_themes_menu.add_command(
            label="Superhero", command=lambda: self._apply_theme("superhero"))
        dark_themes_menu.add_command(
            label="Solar", command=lambda: self._apply_theme("solar"))

        # Light themes submenu
        light_themes_menu = Menu(theme_menu, tearoff=0)
        theme_menu.add_cascade(label="Light Themes", menu=light_themes_menu)
        light_themes_menu.add_command(
            label="Flatly", command=lambda: self._apply_theme("flatly"))
        light_themes_menu.add_command(
            label="Litera", command=lambda: self._apply_theme("litera"))
        light_themes_menu.add_command(
            label="Minty", command=lambda: self._apply_theme("minty"))
        light_themes_menu.add_command(
            label="Pulse", command=lambda: self._apply_theme("pulse"))
        light_themes_menu.add_command(
            label="Sandstone", command=lambda: self._apply_theme("sandstone"))
        light_themes_menu.add_command(
            label="Yeti", command=lambda: self._apply_theme("yeti"))

    def _apply_theme(self, theme_name):
        """
        Applies the selected theme.

        Args:
            theme_name (str): Name of the theme to apply
        """
        self.current_theme = theme_name
        self.app_window.style.theme_use(theme_name)

    # ═══════════════════════════════════════════════════════════
    # NOTEBOOK SECTION (TABBED INTERFACE)
    # ═══════════════════════════════════════════════════════════

    def _setup_notebook(self, parent):
        """
        Creates the main notebook with tabs for different functionalities.

        Tabs:
        - Tab 1: Similarity Search (find duplicate images)
        - Tab 2: Rename Images (batch renaming)
        """
        # Create notebook widget
        self.notebook = ttk.Notebook(parent)
        self.notebook.grid(row=1, column=1, sticky='nsew', pady=(0, 5))

        # Tab 1: Welcome
        self._setup_welcome_tab()

        # Tab 1: Similarity Search
        self._setup_similarity_tab()

        # Tab 2: Rename Images
        self._setup_rename_tab()

        # Notebook tabs configuration
        style = ttk.Style()
        style.configure('TNotebook', tabposition='n')
        style.configure("TNotebook.Tab", width=100, anchor="center")

    # ═══════════════════════════════════════════════════════════
    # Tab: WELCOME
    # ═══════════════════════════════════════════════════════════

    def _setup_welcome_tab(self):
        """
        Creates the Welcome tab.

        Layout (Grid-based, 1-indexed):
        - Row 1: Text zone 
        """
        # Create tab frame
        welcome_frame = ttk.Frame(self.notebook)
        self.notebook.add(welcome_frame, text="Welcome")

        # Configure grid weights
        welcome_frame.columnconfigure(1, weight=1)
        welcome_frame.rowconfigure(1, weight=1)  # expandable

        # Row 1: Welcome text
        welcome_section = ttk.Label(welcome_frame, text='Some text')
        welcome_section.grid(row=1, column=1, sticky='nsew', padx=5, pady=5)

    # ═══════════════════════════════════════════════════════════
    # Tab: SIMILARITY
    # ═══════════════════════════════════════════════════════════

    def _setup_similarity_tab(self):
        """
        Creates the Similarity Search tab.

        Layout (Grid-based, 1-indexed):
        - Row 1: Top controls (folder selection + parameters)
        - Row 2: Image comparison panel (expandable)
        """
        # Create tab frame
        similarity_frame = ttk.Frame(self.notebook)
        self.notebook.add(similarity_frame, text="Similarity Search")

        # Configure grid weights
        similarity_frame.columnconfigure(1, weight=1)
        # Top controls: fixed height
        similarity_frame.rowconfigure(1, weight=0)
        # Comparison panel: expandable
        similarity_frame.rowconfigure(2, weight=1)

        # Row 1: Top controls (folder + parameters)
        self._setup_similarity_controls(similarity_frame)

        # Row 2: Image comparison panel
        self._setup_similarity_panel(similarity_frame)

    # CONTROLS SECTION (Similarity Tab)
    # ═══════════════════════════════════════════════════════════

    def _setup_similarity_controls(self, parent):
        """
        Creates top controls for similarity search tab.

        Grid layout (1 row, 2 columns):
        - Column 1: Folder selection (weight=1)
        - Column 2: Parameters section (weight=3)
        """
        controls_frame = ttk.Frame(parent)
        controls_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        # Configure grid weights
        controls_frame.columnconfigure(1, weight=1)  # Folder section
        controls_frame.columnconfigure(2, weight=3)  # Parameters section

        # Column 1: Folder selection
        self._setup_folder_section(controls_frame, row=1, column=1)

        # Column 2: Parameters and actions
        self._setup_similarity_actions_section(controls_frame, row=1, column=2)

    def _setup_folder_section(self, parent, row, column):
        """
        Common folder selection section used in multiple tabs.

        Args:
            parent: Parent widget
            row: Grid row position
            column: Grid column position

        Contains:
        - Row 1: Select Folder button
        - Row 2: Current folder path label

        Returns:
            The folder section labelframe
        """
        section = ttk.Labelframe(parent, text=" Folder: ")
        section.grid(row=row, column=column, padx=5, pady=5, sticky='nsew')

        # Configure internal grid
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

        # Path label - create for each tab and store in list
        if not hasattr(self, 'folder_path_labels'):
            self.folder_path_labels = []

        path_label = ttk.Label(
            section,
            text="No folder selected",
            wraplength=350
        )
        path_label.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        self.folder_path_labels.append(path_label)

        return section

    def _setup_similarity_actions_section(self, parent, row, column):
        """
        Actions section with parameters and buttons.

        Contains:
        - Row 1: Parameters (threshold, hash size)
        - Row 2: Action buttons (Start, Stop)
        - Row 3: Progress tracking (status, progress bar)
        """
        section = ttk.Labelframe(parent, text=" Parameters & Actions ")
        section.grid(row=row, column=column, padx=5, pady=5, sticky='nsew')

        # Configure internal grid for responsive columns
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
        self.threshold_entry = ttk.Entry(parent)
        self.threshold_entry.insert(0, str(self.app.threshold))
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
        self.hash_size_entry = ttk.Entry(parent)
        self.hash_size_entry.insert(0, str(self.app.hash_size))
        self.hash_size_entry.grid(row=1, column=4, padx=5, pady=5, sticky='w')
        add_range_validation(self.hash_size_entry, 8, 16, when='focus')
        ToolTip(
            self.hash_size_entry,
            text="Hash size for image comparison (8-16)\n• Higher = more precise but slower\n• Lower = faster but less accurate\n• Recommended: 8 for standard use, 12-16 for high precision",
            bootstyle="info"
        )

        # K-d Tree Optimization checkbox (Row 2)
        self.lsh_checkbox = ttk.Checkbutton(
            parent,
            text="Use K-d Tree Optimization (faster for >100 images)",
            variable=self.use_lsh_var,
            bootstyle="success-round-toggle"
        )
        self.lsh_checkbox.grid(row=2, column=1, columnspan=2, padx=5, pady=5, sticky='w')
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
        # Start button (dynamic state - needs self.)
        self.start_button = ttk.Button(
            parent,
            text="Start Finding Similarity",
            bootstyle="success",
            command=self.app.start_similarity_process,
            state='disabled'
        )
        ToolTip(
            self.start_button,
            text="Start analyzing images to find duplicates\n• Compares all images in the selected folder\n• Uses perceptual hashing algorithm\n• Can be stopped at any time",
            bootstyle="info"
        )
        self.start_button.grid(
            row=3, column=1, columnspan=2, padx=5, pady=5, sticky='ew')

        # Stop button (dynamic state - needs self.)
        self.stop_button = ttk.Button(
            parent,
            text="Stop",
            bootstyle="danger-outline",
            command=self.app.stop_similarity_process,
            state='disabled'
        )
        ToolTip(
            self.stop_button,
            text="Stop the current similarity search\n• Safely interrupts the analysis\n• Progress is saved up to the current pair",
            bootstyle="info"
        )
        self.stop_button.grid(row=3, column=3, columnspan=2,
                              padx=5, pady=5, sticky='ew')

    def _setup_progress_tracking(self, parent):
        """Creates modern progress tracking with progress bar."""
        # Container for progress widget
        progress_container = ttk.Frame(parent)
        progress_container.grid(
            row=4, column=1, columnspan=4, padx=5, pady=5, sticky='ew')
        progress_container.grid_columnconfigure(1, weight=1)

        # Floodgauge: Modern progress indicator with text inside
        self.progress_bar = ttk.Floodgauge(
            progress_container,
            bootstyle="info",
            font=("Helvetica", 10, "bold"),
            thickness=16,
            mode='determinate',
            maximum=100,
            value=0,
            text="Status: Idle"
        )
        self.progress_bar.grid(row=1, column=1, sticky='ew', pady=2)

        # Internal state for tracking
        self._progress_status = "Status: Idle"
        self._progress_value = 0.0

    def update_progress_status(self, text: str):
        """
        Updates the status text of the progress bar.

        Args:
            text: Status message (e.g., "Calculating hashes", "Comparing images")
        """
        self._progress_status = text
        self._refresh_progress_display()

    def update_progress_value(self, percentage: float):
        """
        Updates the progress value (0-100%).

        Args:
            percentage: Progress value between 0.0 and 100.0
        """
        self._progress_value = percentage
        self._refresh_progress_display()

    def update_progress(self, text: str, percentage: float):
        """
        Updates both status text and progress value in one call.

        Args:
            text: Status message
            percentage: Progress value between 0.0 and 100.0
        """
        self._progress_status = text
        self._progress_value = percentage
        self._refresh_progress_display()

    def _refresh_progress_display(self):
        """Internal method to update the Floodgauge display."""
        combined_text = f"{self._progress_status} - {self._progress_value:.1f}%"

        # Determine bootstyle based on phase and completion
        # - "info" (cyan): During comparison phase (status contains "Processing")
        # - "primary" (blue): During review phase (status contains "Reviewing")
        # - "success" (green): Review completed (100%)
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

    # ═══════════════════════════════════════════════════════════
    # COMPARISON PANEL SECTION (Similarity Tab)
    # ═══════════════════════════════════════════════════════════

    def _setup_similarity_panel(self, parent):
        """
        Creates the image comparison panel with grid layout.

        Grid layout (3 columns with weights):
        - Column 1: Left image + controls (weight=1, expandable)
        - Column 2: Center info (weight=0, fixed)
        - Column 3: Right image + controls (weight=1, expandable)

        Rows:
        - Row 1: Image displays (weight=1, expandable)
        - Row 2: Image names
        - Row 3: Archive/Skip buttons
        - Row 4: Metadata buttons
        - Row 5: Open images button
        """
        # Main comparison container (needs self. - used in show_images)
        self.image_frame = ttk.Labelframe(parent, text=" Image Comparison ")
        self.image_frame.grid(row=2, column=1, padx=5, pady=5, sticky='nsew')

        # Configure grid weights for responsive layout
        self.image_frame.columnconfigure(
            1, weight=1)  # Left column: expandable
        self.image_frame.columnconfigure(2, weight=0)  # Center column: fixed
        self.image_frame.columnconfigure(
            3, weight=1)  # Right column: expandable
        self.image_frame.rowconfigure(1, weight=1)     # Images row: expandable

        self._setup_image_displays()
        self._setup_image_labels()
        self._setup_archive_controls()
        self._setup_metadata_controls()
        self._setup_open_button()
        self._setup_keyboard_shortcuts()

    def _setup_image_displays(self):
        """Creates image display labels (row 1)."""
        # Left image (dynamic - needs self.)
        self.image_label1 = ttk.Label(self.image_frame)
        self.image_label1.grid(row=1, column=1, padx=0, pady=5)

        # Right image (dynamic - needs self.)
        self.image_label2 = ttk.Label(self.image_frame)
        self.image_label2.grid(row=1, column=3, padx=0, pady=5)

    def _setup_image_labels(self):
        """Creates filename and similarity labels (row 2)."""
        # Left filename (dynamic - needs self.)
        self.image_name_label1 = ttk.Label(
            self.image_frame,
            font=("Helvetica", 10, "bold"),
            foreground="blue"
        )
        self.image_name_label1.grid(row=2, column=1, padx=0, pady=5)

        # Center similarity info (dynamic - needs self.)
        self.info_label = ttk.Label(self.image_frame, text="")
        self.info_label.grid(row=2, column=1, columnspan=3, pady=5)

        # Right filename (dynamic - needs self.)
        self.image_name_label2 = ttk.Label(
            self.image_frame,
            font=("Helvetica", 10, "bold"),
            foreground="blue"
        )
        self.image_name_label2.grid(row=2, column=3, padx=0, pady=5)

    def _setup_archive_controls(self):
        """Creates Archive and Skip buttons (row 3)."""
        # Archive left button (dynamic - needs self.)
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
        self.archive_button1.grid_remove()  # Hidden by default

        # Skip button (dynamic - needs self.)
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
        self.skip_button.grid_remove()  # Hidden by default

        # Archive right button (dynamic - needs self.)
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
        self.archive_button2.grid_remove()  # Hidden by default

    def _setup_metadata_controls(self):
        """Creates Show Metadata buttons (row 4)."""
        # Left metadata button (dynamic - needs self.)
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
        self.metadata_button1.grid_remove()  # Hidden by default

        # Right metadata button (dynamic - needs self.)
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
        self.metadata_button2.grid_remove()  # Hidden by default

    def _setup_open_button(self):
        """Creates Open Images button (row 5)."""
        # Open images button (dynamic - needs self.)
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
        self.open_button.grid_remove()  # Hidden by default

    def _setup_keyboard_shortcuts(self):
        """Binds keyboard shortcuts for quick actions."""
        # Left arrow: archive left image
        self.app_window.bind(
            '<Left>',
            lambda _: self.set_archive_choice(self.current_image_path1)
        )

        # Right arrow: archive right image
        self.app_window.bind(
            '<Right>',
            lambda _: self.set_archive_choice(self.current_image_path2)
        )

        # Down arrow: skip
        self.app_window.bind('<Down>', lambda _: self.skip_operation())

    # ═══════════════════════════════════════════════════════════
    # TAB 3: RENAME IMAGES
    # ═══════════════════════════════════════════════════════════

    def _setup_rename_tab(self):
        """
        Creates the Rename Images tab.

        Layout (Grid-based, 1-indexed):
        - Row 1: Top controls (folder selection + rename button)
        - Row 2: Rename interface (placeholder for now)
        """
        # Create tab frame
        rename_frame = ttk.Frame(self.notebook)
        self.notebook.add(rename_frame, text="Rename Images")

        # Configure grid weights
        rename_frame.columnconfigure(1, weight=1)
        rename_frame.rowconfigure(1, weight=0)  # Top controls: fixed height
        rename_frame.rowconfigure(2, weight=1)  # Rename panel: expandable

        # Row 1: Top controls
        self._setup_rename_controls(rename_frame)

        # Row 2: Rename interface placeholder
        self._setup_rename_interface(rename_frame)

    # CONTROLS SECTION (Rename Tab)
    # ═══════════════════════════════════════════════════════════

    def _setup_rename_controls(self, parent):
        """
        Creates top controls for rename tab (just folder selection).

         Grid layout (1 row, 2 columns):
        - Column 1: Folder selection (weight=1)
        - Column 2: Parameters section (weight=3)
        """
        controls_frame = ttk.Frame(parent)
        controls_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        # Configure grid weights
        controls_frame.columnconfigure(1, weight=1)  # Folder section
        controls_frame.columnconfigure(2, weight=3)  # Parameters section

        # Column 1: Folder selection
        self._setup_folder_section(controls_frame, row=1, column=1)

        # Column 2: Parameters and actions
        self._setup_rename_actions_section(controls_frame, row=1, column=2)

    def _setup_rename_actions_section(self, parent, row, column):
        """
        Actions section with parameters and buttons.

        Contains:
        - Row 1: Parameters (name sufixe)
        - Row 2: Rename example
        - Row 3: Action buttons (Start)
        """
        section = ttk.Labelframe(parent, text=" Parameters & Actions ")
        section.grid(row=row, column=column, padx=5, pady=5, sticky='nsew')

        # Configure internal grid for responsive columns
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
            text=(
                f"Exemple: IMG_1234.jpg -> {example_time}.jpg"
            ),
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

    def _setup_rename_interface(self, parent):
        """
        Creates the rename interface panel with full functionality.

        Grid layout (rows):
        - Row 1: Explanation
        - Row 2: Example
        - Row 3: Options (suffix)
        - Row 4: Rename button
        - Row 5: Results (expandable)
        """
        # Main container
        interface_frame = ttk.Frame(parent)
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
            font=("Consolas", 12)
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
            text=(
                f"Exemple: IMG_1234.jpg -> {new_name}.jpg"
            )
        )

    def _execute_rename(self):
        """Executes the rename operation on images in the selected folder."""
        folder = self.app.image_folder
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

    # ═══════════════════════════════════════════════════════════
    # LOG SECTION (BOTTOM OF MAIN WINDOW)
    # ═══════════════════════════════════════════════════════════

    def _setup_log_section(self, parent):
        """
        Log section with collapsible frame to save space.

        Redirects stdout/stderr to this widget.
        """
        # Create container for collapsible frame
        log_container = ttk.Frame(parent)
        log_container.grid(row=2, column=1, padx=5, pady=(0, 5), sticky='ew')
        log_container.columnconfigure(1, weight=1)

        # Create collapsible button
        self.log_collapsed = BooleanVar(value=False)
        log_toggle_btn = ttk.Checkbutton(
            log_container,
            text="▼ Show Logs",
            variable=self.log_collapsed,
            command=self._toggle_log_section,
            bootstyle="toolbutton"
        )
        log_toggle_btn.grid(row=1, column=1, sticky='w', padx=5)

        # Collapsible content frame
        self.log_content_frame = ttk.Frame(log_container)
        self.log_content_frame.grid(
            row=2, column=1, sticky='nsew', padx=5, pady=(5, 0))
        self.log_content_frame.columnconfigure(1, weight=1)
        self.log_content_frame.rowconfigure(1, weight=1)
        self.log_content_frame.grid_remove()  # Initially collapsed

        # Log text widget (dynamic - needs self.)
        self.log_text = ttk.Text(
            self.log_content_frame,
            height=6,
            state='disabled',
            wrap='word',
            font=("Consolas", 9)
        )
        self.log_text.grid(row=1, column=1, sticky='nsew', padx=0, pady=0)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            self.log_content_frame, command=self.log_text.yview)
        scrollbar.grid(row=1, column=2, sticky='ns', pady=2)
        self.log_text.config(yscrollcommand=scrollbar.set)

        # Configure text tags for colored output
        self.log_text.tag_configure("normal", foreground="black")
        self.log_text.tag_configure(
            "image_name",
            foreground="blue",
            font=font.Font(weight="bold")
        )

        # Redirect stdout/stderr
        sys.stdout = self.TextRedirector(self.log_text, "stdout")
        sys.stderr = self.TextRedirector(self.log_text, "stderr")

    def _toggle_log_section(self):
        """Toggles the visibility of the log section."""
        if self.log_collapsed.get():
            self.log_content_frame.grid()
        else:
            self.log_content_frame.grid_remove()

    # ═══════════════════════════════════════════════════════════
    # settings RESTORATION
    # ═══════════════════════════════════════════════════════════

    def _restore_settings(self):
        """Restores last folder from settings if available."""
        if self.settings and self.settings.last_folder:
            if os.path.exists(self.settings.last_folder):
                # Update all folder path labels
                if hasattr(self, 'folder_path_labels'):
                    for label in self.folder_path_labels:
                        label.config(
                            text=f"Folder selected: {self.settings.last_folder}")
                self.start_button.config(state='normal')

    # ═══════════════════════════════════════════════════════════
    # WINDOW RESIZE HANDLING
    # ═══════════════════════════════════════════════════════════

    def _on_window_resize(self, event):
        """
        Handles window resize events for responsive image display.

        When the window is resized, this method updates the image display
        to fit the new dimensions while maintaining aspect ratio.

        Args:
            event: The Configure event containing window dimensions
        """
        # Don't process events during shutdown
        if self._is_closing:
            return

        # Only handle resize events for the app_window window (not child widgets)
        if event.widget != self.app_window:
            return

        # Check if images are currently displayed
        if not hasattr(self, 'current_image_path1') or not self.current_image_path1:
            return

        # Debounce: only update after resize is complete
        # Cancel previous scheduled update if any
        if self._resize_after_id:
            self.app_window.after_cancel(self._resize_after_id)

        # Schedule image update after 200ms of no resize activity
        self._resize_after_id = self.app_window.after(
            200, self._update_image_display)

    def _update_image_display(self):
        """
        Updates the displayed images to fit current window size.

        This method is called after window resize to refresh the image
        thumbnails with appropriate dimensions.
        """
        # Don't update during shutdown
        if self._is_closing:
            return

        if not hasattr(self, 'current_image_path1') or not self.current_image_path1:
            return

        try:
            # Reload and redisplay images with new dimensions
            img1 = Image.open(self.current_image_path1)
            img2 = Image.open(self.current_image_path2)

            # Get current frame dimensions
            frame_width = self.image_frame.winfo_width() // 2 - 20
            frame_height = self.image_frame.winfo_height() - 60

            # Avoid division by zero or negative sizes
            if frame_width <= 0 or frame_height <= 0:
                return

            # Resize images while maintaining aspect ratio
            img1.thumbnail((frame_width, frame_height), Image.LANCZOS)
            img2.thumbnail((frame_width, frame_height), Image.LANCZOS)

            # Update PhotoImage references
            self.img1_tk = ImageTk.PhotoImage(img1)
            self.img2_tk = ImageTk.PhotoImage(img2)

            # Update labels
            self.image_label1.config(image=self.img1_tk)
            self.image_label2.config(image=self.img2_tk)

        except Exception:
            # Silently ignore errors during resize (e.g., file deleted, corrupted)
            pass

    def _on_app_window_closing(self):
        """
        Handles application closing cleanup.

        Cancels any pending callbacks and performs cleanup before closing.
        """
        # Set closing flag to prevent new callbacks
        self._is_closing = True

        # Cancel pending resize callback if any
        if self._resize_after_id:
            try:
                self.app_window.after_cancel(self._resize_after_id)
                self._resize_after_id = None
            except Exception:
                pass

        # Call the app's close handler (which saves settings and exits)
        if hasattr(self.app, 'close_app'):
            self.app.close_app()
        else:
            # Fallback: just destroy the window
            self.app_window.destroy()

    def select_folder(self):
        """
        Opens a dialog to select the folder containing images.
        Starts from last used folder if available.
        """
        try:
            # Start from last folder if available
            initial_dir = self.app.image_folder if self.app.image_folder else None

            self.app.image_folder = filedialog.askdirectory(
                initialdir=initial_dir)
            if self.app.image_folder:
                # Update all folder path labels
                if hasattr(self, 'folder_path_labels'):
                    for label in self.folder_path_labels:
                        label.config(
                            text=f"Folder selected: {self.app.image_folder}")
                self.start_button.config(state='normal')
        except Exception as e:
            notifier.error("Failed to select folder", exception=e)

    def show_images(self, image_path1, image_path2, similarity_score):
        """
        Displays two images side by side with their similarity score.

        Args:
            image_path1 (str): The path to the first image.
            image_path2 (str): The path to the second image.
            similarity_score (float): The similarity score between the two images, in percentage.

        Returns:
            str: The path of the selected image to be archived, or None if skipped.
        """
        self.current_image_path1 = image_path1
        self.current_image_path2 = image_path2

        try:
            img1 = Image.open(image_path1)
            img2 = Image.open(image_path2)
        except Exception as e:
            notifier.error("Error opening images", exeption=e)
            return None

        # Get the dimensions of the image frame
        frame_width = self.image_frame.winfo_width() // 2 - 20
        frame_height = self.image_frame.winfo_height() - 60

        # Resize images while maintaining aspect ratio
        img1.thumbnail((frame_width, frame_height), Image.LANCZOS)
        img2.thumbnail((frame_width, frame_height), Image.LANCZOS)

        self.img1_tk = ImageTk.PhotoImage(img1)
        self.img2_tk = ImageTk.PhotoImage(img2)

        self.image_label1.config(image=self.img1_tk)
        self.image_label2.config(image=self.img2_tk)

        # Update labels with image names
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
        self.app_window.wait_variable(self.choice_var)

        return self.choice

    def set_archive_choice(self, selected_image_path):
        """
        Sets the selected image to be archived.

        Args:
            selected_image_path (str): The path to the selected image.
        """
        self.choice = selected_image_path
        self.choice_var.set(True)

    def skip_operation(self):
        """
        Skips the current operation.
        """
        self.choice = None
        self.choice_var.set(True)

    def force_stop_review(self):
        """
        Forces the review to stop by setting choice and triggering the variable.
        Called when user clicks the stop button during review.
        """
        if hasattr(self, 'choice_var') and hasattr(self, 'choice'):
            self.choice = None
            self.choice_var.set(True)
            # Force immediate event processing to unblock wait_variable
            self.app_window.update_idletasks()

    def show_metadata(self, image_path):
        """
        Display metadata information for an image.

        Args:
            image_path (str): Path to the image file
        """
        try:
            if not image_path or not os.path.exists(image_path):
                notifier.error(
                    "Image file not found or not selected.",
                    show_dialog=True
                )
                return

            # Create and show metadata viewer
            viewer = MetadataViewer(self.app_window, image_path)
            viewer.show()

        except Exception as e:
            notifier.error("Failed to display metadata", exception=e)

    def open_images(self):
        """
        Opens the compared images using the default OS program.
        """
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

    def open_help(self):
        """
        Convert README.md to HTML and open it in the default browser.

        This method:
        1. Finds the README.md file
        2. Converts it to HTML
        3. Opens it in the default browser
        """
        try:
            readme_path = self._find_readme_path()
            if not readme_path:
                return

            html_content = self._convert_markdown_to_html(readme_path)
            temp_html_path = self._save_html_to_temp(html_content)
            self._open_in_browser(temp_html_path)

        except Exception as e:
            notifier.error(f"Unable to open help", exception=e)

    def _find_readme_path(self):
        """
        Finds the README.md file path.

        Returns:
            str: Path to README.md, or None if not found
        """
        if getattr(sys, 'frozen', False):
            # If in PyInstaller executable
            base_path = sys._MEIPASS
        else:
            # If in development
            base_path = os.path.abspath(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            )

        readme_path = os.path.join(base_path, 'docs/README.md')

        if not os.path.exists(readme_path):
            notifier.error("README.md file not found.", show_dialog=True)
            return None

        return readme_path

    def _convert_markdown_to_html(self, readme_path):
        """
        Converts markdown file to HTML with styling.

        Args:
            readme_path (str): Path to the markdown file

        Returns:
            str: HTML content
        """
        # Read markdown content
        with open(readme_path, 'r', encoding='utf-8') as f:
            markdown_content = f.read()

        # Convert markdown to HTML
        html_body = markdown.markdown(
            markdown_content,
            extensions=['tables', 'fenced_code', 'sane_lists']
        )

        # Try to load template, fallback to inline HTML if not found
        template_path = self._get_template_path()
        if template_path and os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template = f.read()
            return template.replace('{content}', html_body)
        else:
            # Fallback to inline HTML if template not found
            return self._create_inline_html(html_body)

    def _get_template_path(self):
        """
        Gets the path to the HTML template.

        Returns:
            str: Path to template file
        """
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.abspath(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            )

        return os.path.join(base_path, 'assets', 'templates', 'help_template.html')

    def _create_inline_html(self, body_content):
        """
        Creates inline HTML as fallback when template is not found.

        Args:
            body_content (str): HTML body content

        Returns:
            str: Complete HTML document
        """
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>PhotoTwin Help</title>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; max-width: 900px;
                margin: 0 auto; padding: 20px; background-color: #f8f9fa; }}
        h1 {{ color: #2c3e50; border-bottom: 2px solid #eee; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        h3 {{ color: #7f8c8d; }}
        code {{ background-color: #f1f1f1; padding: 2px 4px; border-radius: 4px; }}
        pre {{ background-color: #f1f1f1; padding: 15px; border-radius: 5px; overflow-x: auto; }}
    </style>
</head>
<body>
    {body_content}
</body>
</html>"""

    def _save_html_to_temp(self, html_content):
        """
        Saves HTML content to a temporary file.

        Args:
            html_content (str): HTML content to save

        Returns:
            str: Path to the temporary HTML file
        """
        temp_dir = os.path.join(os.path.expanduser('~'), '.phototwin', 'temp')
        os.makedirs(temp_dir, exist_ok=True)

        temp_html_path = os.path.join(temp_dir, 'help.html')
        with open(temp_html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return temp_html_path

    def _open_in_browser(self, file_path):
        """
        Opens a file in the default web browser.

        Args:
            file_path (str): Path to the file to open
        """
        if sys.platform == "win32":
            os.startfile(file_path)
        else:
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.run([opener, file_path])

    def set_fullscreen(self):
        """
        Configures the window to fullscreen mode.
        """
        try:
            self.app_window.state('zoomed')
            self.app_window.bind("<Escape>", self.exit_fullscreen)
        except Exception as e:
            notifier.error("Failed to set fullscreen", exception=e)

    def exit_fullscreen(self, event=None):
        """
        Exits fullscreen mode.

        Args:
            event: The triggering event (default is None).
        """
        try:
            self.app_window.attributes('-fullscreen', False)
        except Exception as e:
            notifier.error("Failed to exit fullscreen", exception=e)

    class TextRedirector:
        """
        Redirects standard output to a Text widget.
        """

        def __init__(self, widget, tag="stdout"):
            """
            Initializes the text redirector.

            Args:
                widget (Text): The Text widget to redirect output to.
                tag (str): The tag to use for the redirected text.
            """
            self.widget = widget
            self.tag = tag

        def write(self, str):
            """
            Writes text to the Text widget with appropriate tags.

            Args:
                str (str): The text to write.
            """
            try:
                self.widget.config(state='normal')
                # Use tags to color and bold the text
                if "Comparing" in str:
                    parts = str.split("Comparing")
                    self.widget.insert(END, parts[0], (self.tag,))
                    self.widget.insert(END, "Comparing ", (self.tag,))
                    image_names_part = parts[1].split(": Similarity Score")[0]
                    image_names = image_names_part.split(" with ")
                    # Extract only the file names
                    image_name1 = os.path.basename(image_names[0])
                    image_name2 = os.path.basename(image_names[1])
                    self.widget.insert(END, image_name1, ("image_name",))
                    self.widget.insert(END, " with ", (self.tag,))
                    self.widget.insert(END, image_name2, ("image_name",))
                    self.widget.insert(END, ": Similarity Score", (self.tag,))
                    self.widget.insert(
                        END,
                        parts[1].split(": Similarity Score")[1],
                        (self.tag,)
                    )
                elif "Moving similar image" in str:
                    parts = str.split(
                        "Moving similar image to archive_PhotoTwin: ")
                    self.widget.insert(END, parts[0], (self.tag,))
                    # Extract only the file name
                    image_name = os.path.basename(parts[1])
                    self.widget.insert(END, image_name, ("image_name",))
                else:
                    self.widget.insert(END, str, (self.tag,))
                self.widget.see(END)
                self.widget.config(state='disabled')
            except Exception as e:
                notifier.error("Error redirecting text", exception=e)

        def flush(self):
            """
            Flushes the text redirector buffer.
            """
            pass
