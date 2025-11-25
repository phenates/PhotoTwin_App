#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vulture Whitelist for PhotoTwin Application

This file contains false positives that should be ignored by the dead code detector.
These are typically:
- Tkinter callback methods (called by the framework)
- MVC pattern methods (called via dependency injection)
- Hook methods (called by lifecycle events)
- Entry points (called externally)
"""

# Tkinter/ttkbootstrap callbacks and lifecycle methods
_.on_show  # Called by MainApp when frame is displayed
_.on_closing  # Called by Tkinter when window is closing
_.cleanup  # Called by MainApp on shutdown
_.update_idletasks  # Tkinter method
_.mainloop  # Tkinter method
_.after  # Tkinter method
_.after_cancel  # Tkinter method

# UI event handlers (called by Tkinter bindings)
_.on_resize  # Window resize event
_.on_mousewheel  # Mouse wheel event
_.on_key_press  # Keyboard event
_.set_archive_choice  # Keyboard binding
_.skip_operation  # Keyboard binding
_.go_to_previous  # Keyboard binding
_.rotate_images  # Keyboard binding
_.show_metadata  # Button callback

# MVC Controller methods (called via dependency injection)
_.start  # Start button callback
_.stop  # Stop button callback
_.pause  # Pause button callback
_.resume  # Resume button callback

# Process callbacks (called by worker threads)
_.progress_callback  # Worker thread progress callback
_.completion_callback  # Worker thread completion callback

# File utilities (may be called dynamically)
_.move_file  # FileUtils method
_.copy_file  # FileUtils method
_.delete_file  # FileUtils method

# Notifier methods (logging/notification system)
_.debug  # Logging method
_.info  # Logging method
_.warning  # Logging method
_.error  # Logging method
_.success  # Logging method

# Image metadata viewer
_.show_metadata_window  # Called by metadata buttons

# Configuration constants (imported but may appear unused)
_.ARCHIVE_FOLDER_NAME  # Used in string formatting
_.SUPPORTED_IMAGE_FORMATS  # Used in tuple operations
_.DEFAULT_THRESHOLD  # Default configuration
_.DEFAULT_HASH_SIZE  # Default configuration

# Entry points
_.main  # Script entry point
_.run  # Application entry point
