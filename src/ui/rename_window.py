#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rename Window for PhotoTwin Application

Window dedicated to renaming images based on their shooting date.
"""

import os
from tkinter import Toplevel, END, filedialog, messagebox, Text
from tkinter import ttk
from datetime import datetime, timedelta

from src.core.image_renamer import ImageRenamer


class RenameWindow(Toplevel):
    """Window dedicated to renaming images"""

    def __init__(self, parent, app):
        """
        Initialize the rename window.

        Args:
            parent: Parent window
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        self.title("Rename Images")
        self.geometry("800x600")

        # Create the interface
        self.create_ui()

        # Center positioning on the parent window
        self.transient(parent)
        self.grab_set()

    def create_ui(self):
        """Creates the interface of the renaming window"""
        # Main frame
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Explanation area
        explanation_frame = ttk.LabelFrame(
            main_frame,
            text=" Functionality: ",
            padding="10"
        )
        explanation_frame.pack(fill="x", pady=(0, 10))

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

        # Dynamic example
        example_frame = ttk.LabelFrame(main_frame, text=" Example: ", padding="10")
        example_frame.pack(fill="x", pady=(0, 10))

        # Example date (one week before today)
        example_date = datetime.now() - timedelta(days=7)
        example_time = example_date.strftime('%Y-%m-%d_%H-%M')

        self.example_label = ttk.Label(
            example_frame,
            text=(
                f"For a photo taken on {example_date.strftime('%d/%m/%Y at %H:%M')}\n"
                f"Original name: IMG_1234.jpg\n"
                f"→ New name: {example_time}.jpg"
            ),
            justify="left"
        )
        self.example_label.pack(fill="x", pady=5)

        # Source folder
        source_frame = ttk.LabelFrame(main_frame, text=" Source Folder: ", padding="5")
        source_frame.pack(fill="x", pady=(0, 10))

        self.source_entry = ttk.Entry(source_frame)
        self.source_entry.pack(side="left", fill="x", expand=True, padx=5)

        # Use the default comparison folder
        if hasattr(self.app, 'image_folder') and self.app.image_folder:
            self.source_entry.insert(0, self.app.image_folder)

        ttk.Button(
            source_frame,
            text="Browse",
            command=self.select_folder
        ).pack(side="right", padx=5)

        # Suffix
        suffix_frame = ttk.LabelFrame(main_frame, text=" Options: ", padding="5")
        suffix_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(suffix_frame, text="Suffix (optional):").pack(side="left", padx=5)
        self.suffix_entry = ttk.Entry(suffix_frame)
        self.suffix_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.suffix_entry.bind('<KeyRelease>', self.update_example)

        # Rename button
        ttk.Button(
            main_frame,
            text="Rename Images",
            command=self.rename_images
        ).pack(pady=10)

        # Results area
        results_frame = ttk.LabelFrame(main_frame, text=" Results: ", padding="5")
        results_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.results_text = Text(results_frame, wrap="word", height=10)
        self.results_text.pack(fill="both", expand=True)

    def select_folder(self):
        """Selects the source folder"""
        folder = filedialog.askdirectory()
        if folder:
            self.source_entry.delete(0, END)
            self.source_entry.insert(0, folder)

    def rename_images(self):
        """Renames the images in the selected folder"""
        folder = self.source_entry.get()
        suffix = self.suffix_entry.get().strip()

        if not folder:
            messagebox.showerror("Error", "Please select a source folder")
            return

        if not os.path.exists(folder):
            messagebox.showerror("Error", "The selected folder does not exist")
            return

        # Rename images
        results = ImageRenamer.rename_folder(folder, suffix)

        # Display results
        self.results_text.delete(1.0, END)
        success_count = sum(1 for _, success, _ in results if success)
        self.results_text.insert(
            END,
            f"Renaming completed. {success_count}/{len(results)} images renamed successfully.\n\n"
        )

        for old_name, success, message in results:
            status = "✓" if success else "✗"
            self.results_text.insert(END, f"{status} {old_name} -> {message}\n")

        self.results_text.see(END)

    def update_example(self, event=None):
        """Updates the example with the current suffix"""
        example_date = datetime.now() - timedelta(days=7)
        example_time = example_date.strftime('%Y-%m-%d_%H-%M')
        suffix = self.suffix_entry.get().strip()

        if suffix:
            new_name = f"{example_time}_{suffix}.jpg"
        else:
            new_name = f"{example_time}.jpg"

        self.example_label.config(
            text=(
                f"For a photo taken on {example_date.strftime('%d/%m/%Y at %H:%M')}\n"
                f"Original name: IMG_1234.jpg\n"
                f"→ New name: {new_name}"
            )
        )
