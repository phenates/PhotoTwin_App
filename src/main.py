#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PhotoTwinApp v1.0

PhotoTwinApp is a user-friendly application designed to help users identify and manage similar images within a given folder.
By utilizing image hashes to compare files, the application detects duplicate or highly similar images and moves them to a dedicated archive folder.

Key Features:
- Graphical Interface: Easily select the image folder through an intuitive interface.
- Similarity Detection: Utilizes image hashes and a similarity score to compare images.
- Visualization and Choice: Displays similar images side by side for informed decision-making.
- Automated Archiving: Moves selected images to an archive folder for better organization.
- Customization: Adjust the similarity threshold according to your needs.

@author: phenates
License: [License type, if applicable]
"""

import importlib
import os
import sys
from tkinter import PhotoImage, messagebox
from multiprocessing import Manager, freeze_support
from ttkthemes import ThemedTk

from src.config.constants import (
    VERSION,
    APP_NAME,
    DEFAULT_THRESHOLD,
    DEFAULT_HASH_SIZE,
    WELCOME_TEXT,
    REQUIRED_LIBRARIES,
    SUPPORTED_IMAGE_FORMATS,
    ARCHIVE_FOLDER_NAME
)
from src.core.image_processor import ImageProcessor
from src.utils.file_utils import FileUtils
from src.ui.main_window import UIManager


class PhotoTwinApp:
    """
    Main class for the PhotoTwinApp application.

    Attributes:
        root (Tk): The main window of the application.
        threshold (float): The similarity threshold for detecting similar images, in percentage.
        hash_size (int): The size for resizing images before hashing.
        required_libraries (dict): The libraries required for the application.
        image_folder (str): The path to the folder containing images.
        image_hashes (dict): A dictionary to store image hashes.
        hash_cache (dict): A dictionary to cache image hashes.
    """

    def __init__(self, root):
        """
        Initializes the application with default settings and sets up the user interface.

        Args:
            root (Tk): The main window of the application.
        """
        self.root = root
        self.root.title(f"{APP_NAME} {VERSION}")

        # Icon App
        try:
            icon = PhotoImage(file="icon-32.png")
            self.root.iconphoto(True, icon)  # Icon use on Python execution
        except Exception:
            # For Windows .exe package, use icon from pyinstaller
            self.root.iconbitmap(sys.executable)
            pass

        self.threshold = DEFAULT_THRESHOLD
        self.hash_size = DEFAULT_HASH_SIZE
        self.required_libraries = REQUIRED_LIBRARIES
        self.image_folder = ""
        self.image_hashes = {}
        self.hash_cache = Manager().dict()  # Use Manager dict for shared state

        self.ui_manager = UIManager(self.root, self)
        self.image_processor = ImageProcessor()
        self.file_utils = FileUtils()

        self.check_libraries()
        self.ui_manager.setup_ui()
        self.ui_manager.set_fullscreen()

        # Add a cleanup function when the window is closed
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        print(WELCOME_TEXT)

    def on_closing(self):
        """
        Perform cleanup operations when the window is closed.
        """
        try:
            print("Cleaning up resources...")
            self.hash_cache.clear()
            self.image_hashes.clear()
        except Exception as e:
            print(f"Error during cleanup: {e}")
        finally:
            self.root.destroy()

    def check_libraries(self):
        """
        Checks if all required libraries are installed.
        """
        missing_libraries = []
        for library, package in self.required_libraries.items():
            if library not in ["os", "sys", "shutil", "subprocess", "multiprocessing"]:
                try:
                    importlib.import_module(library)
                except ImportError:
                    missing_libraries.append(package)

        if missing_libraries:
            messagebox.showerror(
                "Missing Libraries",
                f"The following libraries are missing: {', '.join(missing_libraries)}\n"
                f"To install them, run the following command:\n"
                f"pip install {' '.join(missing_libraries)}"
            )
            sys.exit(1)

    def start_finding_process(self):
        """
        Starts the process of similarity search.
        """
        try:
            self.ui_manager.status_label.config(text="Processing images...")
            self.image_hashes = {}
            self.find_and_move_process()
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"An error occurred while starting the finding process: {e}"
            )

    def find_and_move_process(self):
        """
        Finds and moves duplicate images in the selected folder.
        """
        # Step 1: Update user-defined settings
        try:
            self.threshold = float(self.ui_manager.threshold_entry.get())
            self.hash_size = int(self.ui_manager.hash_size_entry.get())
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Please enter valid numbers for the threshold and hash size."
            )
            return

        # Step 2: Retrieve and prepare image paths
        try:
            image_paths = [
                os.path.join(self.image_folder, f)
                for f in os.listdir(self.image_folder)
                if f.lower().endswith(SUPPORTED_IMAGE_FORMATS)
            ]
        except Exception as e:
            messagebox.showerror("Error", f"Failed to retrieve image paths: {e}")
            return

        total_images = len(image_paths)
        self.ui_manager.progress_bar.config(mode='determinate', maximum=total_images)
        self.ui_manager.progress_bar.stop()
        progress = 0

        # Step 3: Process images to calculate hashes
        try:
            self.image_hashes = self.image_processor.process_images_in_parallel(
                image_paths,
                self.hash_size
            )
            compared_pairs = set()

            # Step 4: Compare images and move duplicates
            for i, filename in enumerate(image_paths):
                if filename.lower().endswith(SUPPORTED_IMAGE_FORMATS):
                    image_hash = self.image_hashes.get(filename)

                    if image_hash is None:
                        continue

                    duplicate = False
                    for j, existing_filename in enumerate(image_paths):
                        if i >= j:
                            continue
                        if (filename, existing_filename) in compared_pairs or \
                           (existing_filename, filename) in compared_pairs:
                            continue

                        compared_pairs.add((filename, existing_filename))
                        existing_hash = self.image_hashes.get(existing_filename)
                        similarity_score = self.image_processor.calculate_similarity_score(
                            image_hash,
                            existing_hash
                        )
                        print(
                            f"Comparing {filename} with {existing_filename}: "
                            f"Similarity Score = {similarity_score:.2f}%"
                        )

                        if similarity_score >= self.threshold:
                            self.choice = None
                            choice = self.ui_manager.show_images(
                                filename,
                                existing_filename,
                                similarity_score
                            )

                            if choice is None:
                                self.ui_manager.status_label.config(
                                    text="Operation skipped. No files will be moved."
                                )
                                break
                            else:
                                file_to_move = choice

                            archive_folder = os.path.join(
                                self.image_folder,
                                ARCHIVE_FOLDER_NAME
                            )
                            os.makedirs(archive_folder, exist_ok=True)
                            try:
                                archive_path = os.path.join(
                                    archive_folder,
                                    os.path.basename(file_to_move)
                                )
                                print(
                                    f"Moving similar image to {ARCHIVE_FOLDER_NAME}: "
                                    f"{os.path.basename(file_to_move)}"
                                )
                                self.file_utils.move_file(file_to_move, archive_path)
                                duplicate = True
                            except Exception as e:
                                print(
                                    f"Error moving file {os.path.basename(file_to_move)} "
                                    f"to {ARCHIVE_FOLDER_NAME}: {e}"
                                )

                            break

                    if not duplicate:
                        self.image_hashes[filename] = image_hash

                # Step 5: Update progress
                progress += 1
                self.ui_manager.progress_bar['value'] = progress
                percentage = (progress / total_images) * 100
                self.ui_manager.progress_label.config(text=f"{percentage:.2f}%")
                self.ui_manager.status_label.config(
                    text=f"Processing image {progress}/{total_images}"
                )
                self.root.update_idletasks()

        except Exception as e:
            print(f"Error processing images in folder: {e}")
            messagebox.showerror(
                "Error",
                f"An error occurred while processing images: {e}"
            )

        self.ui_manager.status_label.config(text="Similarity search completed.")


def main():
    """
    Main entry point of the application.
    """
    try:
        root = ThemedTk(theme="radiance")
        app = PhotoTwinApp(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    freeze_support()  # Needed for PyInstaller with multiprocessing
    main()
