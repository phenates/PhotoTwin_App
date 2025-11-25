#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Log Manager

Manages the collapsible log widget for displaying application logs.
"""

import os
import sys
from tkinter import END, BooleanVar, font
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

from src.utils.app_notifier import notifier


class LogManager:
    """
    Manages the log widget with collapsible functionality.

    Responsibilities:
    - Create log widget with collapse button
    - Manage visible/hidden state
    - Provide interface to add logs
    - Redirect stdout/stderr
    """

    def __init__(self, parent):
        """
        Initialize the log manager.

        Args:
            parent: Parent widget
        """
        self.parent = parent
        self.log_collapsed = BooleanVar(value=False)
        self.log_text = None
        self.log_content_frame = None

        self._create_log_widget()

    def _create_log_widget(self):
        """Creates the collapsible log widget."""
        # Container for log section
        self.log_container = ttk.Frame(self.parent)
        self.log_container.grid(row=3, column=1, padx=10,
                                pady=(0, 10), sticky='ew')
        self.log_container.columnconfigure(1, weight=1)

        # Collapse toggle button
        log_toggle_btn = ttk.Checkbutton(
            self.log_container,
            text="▼ Show Logs",
            variable=self.log_collapsed,
            command=self.toggle_visibility,
            bootstyle="toolbutton"
        )
        log_toggle_btn.grid(row=1, column=1, sticky='e', padx=5)

        # Collapsible content frame
        self.log_content_frame = ttk.Frame(self.log_container)
        self.log_content_frame.grid(
            row=2, column=1, sticky='nsew', padx=5, pady=(5, 0))
        self.log_content_frame.columnconfigure(1, weight=1)
        self.log_content_frame.rowconfigure(1, weight=1)
        self.log_content_frame.grid_remove()  # Initially collapsed

        # Log text widget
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
            self.log_content_frame,
            command=self.log_text.yview
        )
        scrollbar.grid(row=1, column=2, sticky='ns', pady=2)
        self.log_text.config(yscrollcommand=scrollbar.set)

        # Configure text tags for colored output
        self.log_text.tag_configure("normal", foreground="black")
        self.log_text.tag_configure(
            "image_name",
            foreground="blue",
            font=font.Font(weight="bold")
        )

    def toggle_visibility(self):
        """Toggles the visibility of the log section."""
        if self.log_collapsed.get():
            self.log_content_frame.grid()
        else:
            self.log_content_frame.grid_remove()

    def show(self):
        """Shows the log widget."""
        if not self.log_collapsed.get():
            self.log_collapsed.set(True)
            self.toggle_visibility()

    def hide(self):
        """Hides the log widget."""
        if self.log_collapsed.get():
            self.log_collapsed.set(False)
            self.toggle_visibility()

    def is_visible(self):
        """
        Returns whether the log widget is visible.

        Returns:
            bool: True if visible, False otherwise
        """
        return self.log_collapsed.get()

    def add_log(self, message, tag="normal"):
        """
        Adds a log message to the widget.

        Args:
            message: Log message to add
            tag: Text tag for formatting (default: "normal")
        """
        try:
            self.log_text.config(state='normal')
            self.log_text.insert(END, message, (tag,))
            self.log_text.see(END)
            self.log_text.config(state='disabled')
        except Exception as e:
            notifier.error("Error adding log", exception=e)

    def clear_logs(self):
        """Clears all log messages."""
        try:
            self.log_text.config(state='normal')
            self.log_text.delete(1.0, END)
            self.log_text.config(state='disabled')
        except Exception as e:
            notifier.error("Error clearing logs", exception=e)

    def setup_stdout_redirect(self):
        """Sets up stdout/stderr redirection to the log widget."""
        sys.stdout = self.TextRedirector(self.log_text, "stdout")
        sys.stderr = self.TextRedirector(self.log_text, "stderr")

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
