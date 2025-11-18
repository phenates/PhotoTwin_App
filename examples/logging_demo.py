#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demonstration of the Unified Logging System (AppNotifier)

This script demonstrates all features of the new logging system.
Run this to see how different log levels and notification types work.

Usage:
    python examples/logging_demo.py
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import ttkbootstrap as ttk
from src.utils.app_notifier import notifier, LogLevel


class LoggingDemo:
    """Demo application to showcase AppNotifier features."""

    def __init__(self):
        self.root = ttk.Window(
            title="AppNotifier Demo",
            themename="darkly",
            size=(800, 600)
        )
        self.setup_ui()

    def setup_ui(self):
        """Setup demo UI with buttons for each log level."""
        # Main container
        container = ttk.Frame(self.root, padding=20)
        container.pack(fill='both', expand=True)

        # Title
        title = ttk.Label(
            container,
            text="Unified Logging System Demo",
            font=("Helvetica", 16, "bold")
        )
        title.pack(pady=(0, 20))

        # Buttons frame
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill='x', pady=(0, 20))

        # Create buttons for each log level
        ttk.Button(
            buttons_frame,
            text="DEBUG Message",
            bootstyle="secondary",
            command=self.demo_debug
        ).pack(side='left', padx=5)

        ttk.Button(
            buttons_frame,
            text="INFO Message",
            bootstyle="info",
            command=self.demo_info
        ).pack(side='left', padx=5)

        ttk.Button(
            buttons_frame,
            text="SUCCESS Message",
            bootstyle="success",
            command=self.demo_success
        ).pack(side='left', padx=5)

        ttk.Button(
            buttons_frame,
            text="WARNING Message",
            bootstyle="warning",
            command=self.demo_warning
        ).pack(side='left', padx=5)

        ttk.Button(
            buttons_frame,
            text="ERROR Message",
            bootstyle="danger",
            command=self.demo_error
        ).pack(side='left', padx=5)

        # Second row of buttons
        buttons_frame2 = ttk.Frame(container)
        buttons_frame2.pack(fill='x', pady=(0, 20))

        ttk.Button(
            buttons_frame2,
            text="CRITICAL Error (Dialog)",
            bootstyle="danger",
            command=self.demo_critical
        ).pack(side='left', padx=5)

        ttk.Button(
            buttons_frame2,
            text="Operation Flow",
            bootstyle="primary",
            command=self.demo_operation_flow
        ).pack(side='left', padx=5)

        ttk.Button(
            buttons_frame2,
            text="Progress Demo",
            bootstyle="primary-outline",
            command=self.demo_progress
        ).pack(side='left', padx=5)

        ttk.Button(
            buttons_frame2,
            text="Clear Logs",
            bootstyle="secondary-outline",
            command=self.clear_logs
        ).pack(side='left', padx=5)

        # Log display
        log_frame = ttk.Labelframe(container, text="Log Output", padding=10)
        log_frame.pack(fill='both', expand=True)

        # Text widget for logs
        self.log_text = ttk.Text(
            log_frame,
            wrap='word',
            state='disabled',
            font=("Consolas", 9)
        )
        self.log_text.pack(side='left', fill='both', expand=True)

        # Scrollbar
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.log_text.config(yscrollcommand=scrollbar.set)

        # Connect notifier to this widget
        notifier.set_ui_widget(self.log_text, self.root)

        # Info label
        info_label = ttk.Label(
            container,
            text="💡 Check the console and ~/.phototwin/phototwin.log for complete logs",
            font=("Helvetica", 9),
            bootstyle="info"
        )
        info_label.pack(pady=(10, 0))

    def demo_debug(self):
        """Demonstrate DEBUG level logging."""
        notifier.debug("This is a DEBUG message - only visible in file log, not in UI")
        notifier.info("Note: DEBUG messages don't appear in the UI widget by default (see constants.py)")

    def demo_info(self):
        """Demonstrate INFO level logging."""
        notifier.info("This is an INFO message - appears in file log and UI widget")

    def demo_success(self):
        """Demonstrate SUCCESS level logging."""
        notifier.success("This is a SUCCESS message - shown in green to celebrate achievements!")

    def demo_warning(self):
        """Demonstrate WARNING level logging."""
        notifier.warning("This is a WARNING message - shows toast notification by default")

    def demo_error(self):
        """Demonstrate ERROR level logging."""
        notifier.error("This is an ERROR message - shows toast notification (non-blocking)")

    def demo_critical(self):
        """Demonstrate CRITICAL level logging."""
        notifier.critical("This is a CRITICAL error - shows blocking dialog by default")

    def demo_operation_flow(self):
        """Demonstrate operation convenience methods."""
        notifier.operation_started("Image processing")
        self.root.after(1000, lambda: notifier.info("Processing image 1 of 3..."))
        self.root.after(2000, lambda: notifier.info("Processing image 2 of 3..."))
        self.root.after(3000, lambda: notifier.info("Processing image 3 of 3..."))
        self.root.after(4000, lambda: notifier.operation_completed("Image processing"))

    def demo_progress(self):
        """Demonstrate progress reporting."""
        for i in range(1, 11):
            self.root.after(i * 200, lambda idx=i: notifier.progress(idx, 10, "files"))

    def clear_logs(self):
        """Clear the log widget."""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, 'end')
        self.log_text.config(state='disabled')
        notifier.info("Logs cleared (UI only - file log is persistent)")

    def run(self):
        """Run the demo application."""
        notifier.success("AppNotifier Demo started! Click buttons to test different log levels.")
        self.root.mainloop()


if __name__ == "__main__":
    print("Starting AppNotifier Demo...")
    print("This demo showcases the unified logging system.")
    print("=" * 60)

    demo = LoggingDemo()
    demo.run()
