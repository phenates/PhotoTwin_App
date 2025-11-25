#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Application Notification System for PhotoTwin

This module provides a centralized notification system that intelligently
manages logging to files, UI widgets, and user dialogs.

Features:
- Automatic routing to file logs, UI widget, and dialogs based on severity
- Support for SUCCESS level (between INFO and WARNING)
- Non-blocking toast notifications for errors/warnings
- Thread-safe UI updates
- Configurable via constants.py

Usage:
    from src.utils.app_notifier import AppNotifier, notifier

    # Use singleton instance (recommended)
    notifier.info("Processing started")
    notifier.success("Operation completed")
    notifier.warning("File already exists")
    notifier.error("Failed to open file")
    notifier.critical("Missing required libraries")

    # Or create custom instance
    custom_notifier = AppNotifier()
"""

import logging
from enum import IntEnum
from tkinter import Text
from typing import Optional

from ttkbootstrap.dialogs import Messagebox
from ttkbootstrap.toast import ToastNotification

from src.config.constants import (APP_NAME, DEFAULT_LOG_LEVEL,
                                  DIALOG_AUTO_SHOW_CRITICAL,
                                  DIALOG_AUTO_SHOW_ERROR,
                                  DIALOG_AUTO_SHOW_WARNING,
                                  LOG_FILE_BACKUP_COUNT, LOG_FILE_ENABLED,
                                  LOG_FILE_MAX_BYTES, TOAST_DURATION_MS,
                                  TOAST_ENABLED, TOAST_POSITION,
                                  UI_LOG_ENABLED, UI_LOG_MIN_LEVEL)


class LogLevel(IntEnum):
    """
    Extended log levels including SUCCESS.

    Values align with Python's logging module levels.
    """
    DEBUG = logging.DEBUG        # 10
    INFO = logging.INFO          # 20
    SUCCESS = 25                 # 25 (custom level between INFO and WARNING)
    WARNING = logging.WARNING    # 30
    ERROR = logging.ERROR        # 40
    CRITICAL = logging.CRITICAL  # 50


class AppNotifier:
    """
    Centralized notification system for the application.

    Manages three output channels:
    1. File logging (via Python logging module)
    2. UI text widget (collapsible log section)
    3. User dialogs (Messagebox or Toast notifications)

    Attributes:
        logger: Python logging.Logger instance
        ui_widget: Optional Text widget for UI logging
        app_window: Optional app_window window for scheduling UI updates
    """

    def __init__(self, name: str = 'phototwin'):
        """
        Initialize the AppNotifier.

        Args:
            name: Logger name (default: 'phototwin')
        """
        self.logger = self._setup_logger(name)
        self.ui_widget: Optional[Text] = None
        self.app_window = None
        self._ui_update_queue = []

        # Add SUCCESS level to logging module
        logging.addLevelName(LogLevel.SUCCESS, "SUCCESS")

    def _setup_logger(self, name: str) -> logging.Logger:
        """
        Setup file logger with configuration from constants.

        Args:
            name: Logger name

        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(name)

        # Avoid duplicate handlers
        if logger.handlers:
            return logger

        logger.setLevel(DEFAULT_LOG_LEVEL)

        if LOG_FILE_ENABLED:
            from logging.handlers import RotatingFileHandler
            from pathlib import Path

            # Create log file in user's home directory
            log_dir = Path.home() / '.phototwin'
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = log_dir / 'phototwin.log'

            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=LOG_FILE_MAX_BYTES,
                backupCount=LOG_FILE_BACKUP_COUNT,
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)

        return logger

    def set_ui_widget(self, widget: Text, app_window):
        """
        Register the UI text widget for displaying logs.

        Args:
            widget: tkinter Text widget for log display
            app_window: app_window window for scheduling UI updates
        """
        self.ui_widget = widget
        self.app_window = app_window

        # Configure text tags for colored output
        if widget:
            widget.tag_configure("DEBUG", foreground="gray")
            widget.tag_configure("INFO", foreground="white")
            widget.tag_configure(
                "SUCCESS", foreground="#28a745", font=("Consolas", 9, "bold"))
            widget.tag_configure(
                "WARNING", foreground="#ffc107", font=("Consolas", 9, "bold"))
            widget.tag_configure("ERROR", foreground="#dc3545",
                                 font=("Consolas", 9, "bold"))
            widget.tag_configure(
                "CRITICAL", foreground="#dc3545", font=("Consolas", 10, "bold"))

    def _write_to_ui(self, level: LogLevel, message: str):
        """
        Write message to UI widget if configured and level is sufficient.

        Args:
            level: Log level
            message: Message to display
        """
        if not UI_LOG_ENABLED or not self.ui_widget:
            return

        if level < UI_LOG_MIN_LEVEL:
            return

        def update_ui():
            try:
                self.ui_widget.config(state='normal')
                level_name = logging.getLevelName(level)
                timestamp = self._get_timestamp()
                formatted_message = f"[{timestamp}] {level_name}: {message}\n"
                self.ui_widget.insert('end', formatted_message, (level_name,))
                self.ui_widget.see('end')
                self.ui_widget.config(state='disabled')
            except Exception as e:
                # Fallback to console if UI update fails
                print(f"Failed to update UI log: {e}")

        # Schedule UI update on main thread if app_window is available
        if self.app_window:
            self.app_window.after(0, update_ui)
        else:
            update_ui()

    def _show_dialog(self, level: LogLevel, message: str, title: str = None, force: bool = False):
        """
        Show dialog or toast notification based on level and configuration.

        Args:
            level: Log level
            message: Message to display
            title: Dialog title (default: level name)
            force: Force dialog display regardless of configuration
        """
        if title is None:
            title = logging.getLevelName(level)

        # Determine if dialog should be shown
        show_dialog = force
        show_toast = False

        if not force:
            if level == LogLevel.WARNING:
                show_dialog = DIALOG_AUTO_SHOW_WARNING
                show_toast = TOAST_ENABLED and not show_dialog
            elif level == LogLevel.ERROR:
                show_dialog = DIALOG_AUTO_SHOW_ERROR
                show_toast = TOAST_ENABLED and not show_dialog
            elif level == LogLevel.CRITICAL:
                show_dialog = DIALOG_AUTO_SHOW_CRITICAL

        if show_toast and self.app_window:
            # Show non-blocking toast notification
            self._show_toast(level, message, title)
        elif show_dialog:
            # Show blocking dialog
            self._show_messagebox(level, message, title)

    def _show_toast(self, level: LogLevel, message: str, title: str):
        """
        Show a non-blocking toast notification.

        Args:
            level: Log level
            message: Message to display
            title: Toast title
        """
        if not self.app_window:
            return

        # Map log level to toast style
        style_map = {
            LogLevel.SUCCESS: 'success',
            LogLevel.WARNING: 'warning',
            LogLevel.ERROR: 'danger',
            LogLevel.CRITICAL: 'danger'
        }
        icon_map = {
            LogLevel.SUCCESS: '✔',
            LogLevel.WARNING: '⚠',
            LogLevel.ERROR: '❌',
            LogLevel.CRITICAL: '❌'
        }
        bootstyle = style_map.get(level, 'info')

        def show():
            try:
                toast = ToastNotification(
                    title=f"{APP_NAME}: {title}",
                    message=message,
                    duration=TOAST_DURATION_MS,
                    bootstyle=bootstyle,
                    position=TOAST_POSITION,
                    icon="✔"
                )
                toast.show_toast()
            except Exception as e:
                # Fallback to console
                print(f"Failed to show toast: {e}")

        self.app_window.after(0, show)

    def _show_messagebox(self, level: LogLevel, message: str, title: str):
        """
        Show a blocking messagebox dialog.

        Args:
            level: Log level
            message: Message to display
            title: Dialog title
        """
        def show():
            try:
                if level == LogLevel.CRITICAL or level == LogLevel.ERROR:
                    Messagebox.show_error(message, title)
                elif level == LogLevel.WARNING:
                    Messagebox.show_warning(message, title)
                else:
                    Messagebox.show_info(message, title)
            except Exception as e:
                # Fallback to console
                print(f"Failed to show messagebox: {e}")

        if self.app_window:
            self.app_window.after(0, show)
        else:
            show()

    def _get_timestamp(self) -> str:
        """Get formatted timestamp for UI display."""
        from datetime import datetime
        return datetime.now().strftime('%H:%M:%S')

    # ═══════════════════════════════════════════════════════════
    # PUBLIC API - Main notification methods
    # ═══════════════════════════════════════════════════════════

    def debug(self, message: str):
        """
        Log debug message (file only, not shown in UI).

        Args:
            message: Debug message
        """
        self.logger.debug(message)
        self._write_to_ui(LogLevel.DEBUG, message)

    def info(self, message: str, show_dialog: bool = False):
        """
        Log informational message.

        Args:
            message: Info message
            show_dialog: Force dialog display
        """
        self.logger.info(message)
        self._write_to_ui(LogLevel.INFO, message)
        if show_dialog:
            self._show_dialog(LogLevel.INFO, message, force=True)

    def success(self, message: str, show_dialog: bool = False, show_toast: bool = False):
        """
        Log success message (shown in green).

        Args:
            message: Success message
            show_dialog: Force dialog display
            show_toast: Show toast notification
        """
        self.logger.log(LogLevel.SUCCESS, message)
        self._write_to_ui(LogLevel.SUCCESS, message)

        if show_toast and TOAST_ENABLED:
            self._show_toast(LogLevel.SUCCESS, message, "Success")

        if show_dialog:
            self._show_dialog(LogLevel.SUCCESS, message,
                              title="Success", force=True)

    def warning(self, message: str, show_dialog: bool = None):
        """
        Log warning message.

        Args:
            message: Warning message
            show_dialog: Force dialog display (None = use config default)
        """
        self.logger.warning(message)
        self._write_to_ui(LogLevel.WARNING, message)
        if show_dialog is None:
            self._show_dialog(LogLevel.WARNING, message)
        elif show_dialog:
            self._show_dialog(LogLevel.WARNING, message, force=True)

    def error(self, message: str, exception: Exception = None, show_dialog: bool = None):
        """
        Log error message.

        Args:
            message: Error message
            exception: Optional exception to log
            show_dialog: Force dialog display (None = use config default)
        """
        if exception:
            self.logger.error(f"{message}: {exception}", exc_info=True)
            full_message = f"{message}: {exception}"
        else:
            self.logger.error(message)
            full_message = message

        self._write_to_ui(LogLevel.ERROR, full_message)

        if show_dialog is None:
            self._show_dialog(LogLevel.ERROR, full_message)
        elif show_dialog:
            self._show_dialog(LogLevel.ERROR, full_message, force=True)

    def critical(self, message: str, exception: Exception = None, show_dialog: bool = None):
        """
        Log critical error message.

        Args:
            message: Critical error message
            exception: Optional exception to log
            show_dialog: Force dialog display (None = use config default, defaults to True)
        """
        if exception:
            self.logger.critical(f"{message}: {exception}", exc_info=True)
            full_message = f"{message}: {exception}"
        else:
            self.logger.critical(message)
            full_message = message

        self._write_to_ui(LogLevel.CRITICAL, full_message)

        # Critical errors show dialog by default
        if show_dialog is False:
            pass  # Explicitly disabled
        else:
            self._show_dialog(LogLevel.CRITICAL, full_message, force=True)

    # ═══════════════════════════════════════════════════════════
    # CONVENIENCE METHODS - Common use cases
    # ═══════════════════════════════════════════════════════════

    def operation_started(self, operation: str):
        """Log that an operation has started."""
        self.info(f"{operation} started")

    def operation_completed(self, operation: str):
        """Log that an operation completed successfully."""
        self.success(f"{operation} completed successfully")

    def operation_failed(self, operation: str, error: str, show_dialog: bool = False):
        """Log that an operation failed."""
        self.error(f"{operation} failed: {error}", show_dialog=show_dialog)

    def progress(self, current: int, total: int, item: str = "items"):
        """
        Log progress information.

        Args:
            current: Current progress count
            total: Total count
            item: Item name (default: "items")
        """
        percentage = (current / total * 100) if total > 0 else 0
        self.info(f"Processing {item}: {current}/{total} ({percentage:.1f}%)")

    def file_operation(self, operation: str, filepath: str, success: bool = True):
        """
        Log file operation.

        Args:
            operation: Operation name (e.g., "Opened", "Saved", "Deleted")
            filepath: File path
            success: Whether operation succeeded
        """
        import os
        filename = os.path.basename(filepath)
        if success:
            self.info(f"{operation} {filename}")
        else:
            self.error(f"Failed to {operation.lower()} {filename}")


# ═══════════════════════════════════════════════════════════
# SINGLETON INSTANCE - Use this for most cases
# ═══════════════════════════════════════════════════════════

notifier = AppNotifier()
"""
Global singleton instance of AppNotifier.

Usage:
    from src.utils.app_notifier import notifier

    notifier.info("Application started")
    notifier.success("File saved successfully")
    notifier.error("Failed to load configuration")
"""
