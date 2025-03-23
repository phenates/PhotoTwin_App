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
import shutil
from tkinter import Tk, Label, Button, Frame, LabelFrame, filedialog, messagebox, ttk, BooleanVar, Text, END, font, Entry, Toplevel, PhotoImage
from PIL import Image, ImageTk
import subprocess
from multiprocessing import Pool, Manager, freeze_support
import imagehash
from ttkthemes import ThemedTk
import exifread
from datetime import datetime, timedelta
# import re
import markdown
# from tkinterweb import HtmlFrame

# Constants
VERSION = "v1.0"
DEFAULT_THRESHOLD = 95.0  # Adjusted threshold for normalized similarity score in percentage
DEFAULT_HASH_SIZE = 8  # Default resolution size
DEFAULT_DISPLAY_RESIZE_DIM = 550  # Default display resize dimension
WELCOME_TEXT = """
    !!! Welcome to the PhotoTwin application !!!
    PhotoTwin is designed to help you identify and manage duplicate or highly similar images, and move them to a dedicated archive folder.

    !!! Please use Help button before using this app... !!!
"""
HELP_TEXT = """ Help Text """

class RenameWindow(Toplevel):
    """Window dedicated to renaming images"""

    def __init__(self, parent, app):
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
        explanation_frame = ttk.LabelFrame(main_frame, text=" Functionality: ", padding="10")
        explanation_frame.pack(fill="x", pady=(0, 10))

        explanation_text = """This feature automatically renames your images using their shooting date.

• The new name will be in the format: YYYY-MM-DD_HH-MM
• If a suffix is specified, it will be added after the date
• If multiple images have the same date, a number will be appended
• The date is extracted from EXIF metadata or, if not available, from the file's modification date"""

        ttk.Label(explanation_frame, text=explanation_text, wraplength=700, justify="left").pack(fill="x", pady=5)

        # Dynamic example
        example_frame = ttk.LabelFrame(main_frame, text=" Example: ", padding="10")
        example_frame.pack(fill="x", pady=(0, 10))

        # Example date (one week before today)
        example_date = datetime.now() - timedelta(days=7)
        example_time = example_date.strftime('%Y-%m-%d_%H-%M')

        self.example_label = ttk.Label(example_frame,
            text=f"For a photo taken on {example_date.strftime('%d/%m/%Y at %H:%M')}\n" +
                 f"Original name: IMG_1234.jpg\n" +
                 f"→ New name: {example_time}.jpg",
            justify="left")
        self.example_label.pack(fill="x", pady=5)

        # Source folder
        source_frame = ttk.LabelFrame(main_frame, text=" Source Folder: ", padding="5")
        source_frame.pack(fill="x", pady=(0, 10))

        self.source_entry = ttk.Entry(source_frame)
        self.source_entry.pack(side="left", fill="x", expand=True, padx=5)

        # Use the default comparison folder
        if hasattr(self.app, 'image_folder') and self.app.image_folder:
            self.source_entry.insert(0, self.app.image_folder)

        ttk.Button(source_frame, text="Browse", command=self.select_folder).pack(side="right", padx=5)

        # Suffix
        suffix_frame = ttk.LabelFrame(main_frame, text=" Options: ", padding="5")
        suffix_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(suffix_frame, text="Suffix (optional):").pack(side="left", padx=5)
        self.suffix_entry = ttk.Entry(suffix_frame)
        self.suffix_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.suffix_entry.bind('<KeyRelease>', self.update_example)

        # Rename button
        ttk.Button(main_frame, text="Rename Images", command=self.rename_images).pack(pady=10)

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
        self.results_text.insert(END, f"Renaming completed. {success_count}/{len(results)} images renamed successfully.\n\n")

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
            text=f"For a photo taken on {example_date.strftime('%d/%m/%Y at %H:%M')}\n" +
                 f"Original name: IMG_1234.jpg\n" +
                 f"→ New name: {new_name}")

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
        self.root.title(f"PhotoTwin {VERSION}")
        # Icon App
        try:
            icon = PhotoImage(file="icon-32.png")
            self.root.iconphoto(True, icon) # Icon use on Python execution
        except Exception:
            self.root.iconbitmap(sys.executable) # For Windows .exe package, use icon from pyinstaller
            pass
            


        self.threshold = DEFAULT_THRESHOLD
        self.hash_size = DEFAULT_HASH_SIZE
        self.required_libraries = {
            "PIL": "Pillow",  # For image manipulation
            "tkinter": "tk",  # Graphical interface
            "imagehash": "ImageHash",  # For image hash calculation
            "subprocess": "subprocess",  # For executing system commands
            "multiprocessing": "multiprocessing",  # For parallel processing
            "os": "os",  # Interactions with the operating system
            "sys": "sys",  # Access to certain system variables and functions
            "shutil": "shutil",  # High-level operations on files and collections of files
            "importlib": "importlib"  # For dynamic module importation
        }
        self.image_folder = ""
        self.image_hashes = {}
        self.hash_cache = Manager().dict()  # Use Manager dict for shared state

        self.ui_manager = UIManager(self.root, self)
        self.image_processor = ImageProcessor()
        self.utils = Utils()

        self.check_libraries()
        self.ui_manager.setup_ui()
        self.ui_manager.set_fullscreen()  # Call the method to set fullscreen

        # Add a cleanup function when the window is closed
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        print(WELCOME_TEXT)

    def on_closing(self):
        """
        Perform cleanup operations when the window is closed.
        """
        try:
            print("Cleaning up resources...")
            self.hash_cache.clear()  # Clear the shared hash cache
            self.image_hashes.clear()  # Clear the image hashes dictionary
        except Exception as e:
            print(f"Error during cleanup: {e}")
        finally:
            self.root.destroy()  # Destroy the main window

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
            messagebox.showerror("Missing Libraries", f"The following libraries are missing: {', '.join(missing_libraries)}\nTo install them, run the following command:\npip install {' '.join(missing_libraries)}")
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
            messagebox.showerror("Error", f"An error occurred while starting the finding process: {e}")

    def find_and_move_process(self):
        """
        Finds and moves duplicate images in the selected folder.
        """
        # Step 1: Update user-defined settings
        try:
            self.threshold = float(self.ui_manager.threshold_entry.get())
            self.hash_size = int(self.ui_manager.hash_size_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numbers for the threshold and hash size.")
            return

        # Step 2: Retrieve and prepare image paths
        try:
            image_paths = [os.path.join(self.image_folder, f) for f in os.listdir(self.image_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        except Exception as e:
            messagebox.showerror("Error", f"Failed to retrieve image paths: {e}")
            return

        total_images = len(image_paths)
        self.ui_manager.progress_bar.config(mode='determinate', maximum=total_images)
        self.ui_manager.progress_bar.stop()
        progress = 0

        # Step 3: Process images to calculate hashes
        try:
            self.image_hashes = self.image_processor.process_images_in_parallel(image_paths, self.hash_size)
            compared_pairs = set()

            # Step 4: Compare images and move duplicates
            for i, filename in enumerate(image_paths):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    image_hash = self.image_hashes.get(filename)

                    if image_hash is None:
                        continue

                    duplicate = False
                    for j, existing_filename in enumerate(image_paths):
                        if i >= j:
                            continue
                        if (filename, existing_filename) in compared_pairs or (existing_filename, filename) in compared_pairs:
                            continue

                        compared_pairs.add((filename, existing_filename))
                        existing_hash = self.image_hashes.get(existing_filename)
                        similarity_score = self.image_processor.calculate_similarity_score(image_hash, existing_hash)
                        print(f"Comparing {filename} with {existing_filename}: Similarity Score = {similarity_score:.2f}%")
                        if similarity_score >= self.threshold:
                            self.choice = None
                            choice = self.ui_manager.show_images(filename, existing_filename, similarity_score)

                            if choice is None:
                                self.ui_manager.status_label.config(text="Operation skipped. No files will be moved.")
                                break
                            else:
                                file_to_move = choice

                            archive_folder = os.path.join(self.image_folder, 'archive_PhotoTwin')
                            os.makedirs(archive_folder, exist_ok=True)
                            try:
                                archive_path = os.path.join(archive_folder, os.path.basename(file_to_move))
                                print(f"Moving similar image to archive_PhotoTwin: {os.path.basename(file_to_move)}")
                                self.utils.move_file(file_to_move, archive_path)
                                duplicate = True
                            except Exception as e:
                                print(f"Error moving file {os.path.basename(file_to_move)} to archive_PhotoTwin: {e}")

                            break

                    if not duplicate:
                        self.image_hashes[filename] = image_hash

                # Step 5: Update progress
                progress += 1
                self.ui_manager.progress_bar['value'] = progress
                percentage = (progress / total_images) * 100
                self.ui_manager.progress_label.config(text=f"{percentage:.2f}%")
                self.ui_manager.status_label.config(text=f"Processing image {progress}/{total_images}")
                self.root.update_idletasks()

        except Exception as e:
            print(f"Error processing images in folder: {e}")
            messagebox.showerror("Error", f"An error occurred while processing images: {e}")

        self.ui_manager.status_label.config(text="Similarity search completed.")

    # def open_help(self):
    #     """
    #     Opens a new window displaying help in markdown format
    #     """
    #     try:
    #         help_window = Toplevel(self.root)
    #         help_window.title("PhotoTwin Help")
    #         help_window.geometry("900x700")

    #         # Create the HTML widget
    #         html_frame = HtmlFrame(help_window, messages_enabled=False)
    #         html_frame.pack(fill="both", expand=True)

    #         # Read and convert the markdown file
    #         try:
    #             with open('README.md', 'r', encoding='utf-8') as f:
    #                 markdown_content = f.read()
    #                 html_content = markdown.markdown(markdown_content)

    #             # Add CSS styles to improve appearance
    #             html_content = f"""
    #             <style>
    #                 body {{ font-family: Arial, sans-serif; line-height: 1.6; padding: 20px; }}
    #                 h1 {{ color: #2c3e50; }}
    #                 h2 {{ color: #34495e; border-bottom: 2px solid #eee; padding-bottom: 5px; }}
    #                 h3 {{ color: #7f8c8d; }}
    #                 code {{ background-color: #f8f9fa; padding: 2px 4px; border-radius: 4px; }}
    #                 pre {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; }}
    #                 li {{ margin: 5px 0; }}
    #             </style>
    #             {html_content}
    #             """

    #             html_frame.load_html(html_content)
    #         except FileNotFoundError:
    #             html_frame.load_html("<h1>Error</h1><p>The README.md file was not found.</p>")

    #     except Exception as e:
    #         messagebox.showerror("Error", f"Failed to open help window: {e}")

class ImageProcessor:
    """
    Class for processing images.
    """

    @staticmethod
    def calculate_image_hash(image_path, hash_size):
        """
        Calculates the hash of a given image.

        Args:
            image_path (str): The path to the image.
            hash_size (int): The size for resizing images before hashing.

        Returns:
            imagehash.ImageHash: The hash of the image.
        """
        try:
            image = Image.open(image_path)
            image = image.resize((hash_size, hash_size), Image.LANCZOS)
            image_hash = imagehash.phash(image)
            return image_path, image_hash
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")
            return image_path, None

    @staticmethod
    def calculate_similarity_score(hash1, hash2):
        """
        Calculates the similarity score between two image hashes.

        Args:
            hash1 (imagehash.ImageHash): The first hash.
            hash2 (imagehash.ImageHash): The second hash.

        Returns:
            float: The normalized similarity score between 0 and 100 (percentage).
        """
        try:
            return 100 - ((hash1 - hash2) / len(hash1.hash) ** 2) * 100
        except Exception as e:
            print(f"Error calculating similarity score: {e}")
            return 0.0

    def process_images_in_parallel(self, image_paths, hash_size):
        """
        Processes images in parallel to calculate their hashes.

        Args:
            image_paths (list): List of image paths.
            hash_size (int): The size for resizing images before hashing.

        Returns:
            dict: A dictionary of image paths and their hashes.
        """
        try:
            with Pool() as pool:
                hashes = pool.starmap(self.calculate_image_hash, [(path, hash_size) for path in image_paths])
            return dict(hashes)
        except Exception as e:
            print(f"Error processing images in parallel: {e}")
            return {}

class Utils:
    """
    Utility class for various helper methods.
    """

    @staticmethod
    def move_file(src, dest):
        """
        Moves a file from source to destination.

        Args:
            src (str): The source file path.
            dest (str): The destination file path.
        """
        try:
            shutil.move(src, dest)
        except Exception as e:
            print(f"Error moving file from {src} to {dest}: {e}")

class UIManager:
    """
    Class for managing the user interface.
    """

    def __init__(self, root, app):
        """
        Initializes the UI manager.

        Args:
            root (Tk): The main window of the application.
            app (PhotoTwinApp): The main application instance.
        """
        self.root = root
        self.app = app
        self.current_image_path1 = ""
        self.current_image_path2 = ""
        self.choice = None

    def open_rename_window(self):
        """
        Opens the image renaming window
        """
        try:
            rename_window = RenameWindow(self.root, self.app)
            rename_window.grab_set()  # Make the window modal
        except Exception as e:
            messagebox.showerror("Error", f"Unable to open the renaming window: {e}")

    def setup_ui(self):
        """
        Sets up the user interface of the application.
        """

        # Theme
        # style = ttk.Style() # Themes: 'winnative', 'clam', 'alt', 'default', 'classic', 'vista', 'xpnative'
        # style.theme_use("xpnative")
        # ttk.Style().configure("TLabelframe.Label", padding=15, relief="solid", foreground='red', border=5)
        # ttk.Style().configure("TLabel", padding=6, relief="flat", background="#ccc")
        # ttk.Style().configure("TButton", padding=5, relief="solid", borderwidth = 5)

        # Main frame: contain all widgets
        self.main_frame = Frame(self.root)
        self.main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        # Top Frame: contain three side-by-side areas
        self.top_frame = Frame(self.main_frame, bd=1, relief="flat")
        self.top_frame.pack(side='top', fill='x', pady=5)
        ## Top frame area 1: Folder buttons and path label
        self.top_area1 = ttk.LabelFrame(self.top_frame, text=" Folder: ")
        self.top_area1.pack(side='left', padx=5, pady=5, fill='both', expand=True)
        ### Folder Button & Path label
        self.select_button = ttk.Button(self.top_area1, text="Select Image Folder", command=self.select_folder)
        self.select_button.pack(pady=5)
        self.folder_path_label = ttk.Label(self.top_area1, text="No folder selected", wraplength=250)
        self.folder_path_label.pack(padx=5, pady=5)
        # ### Start Button
        # self.start_button = ttk.Button(self.top_area1, text="Start Finding Similarity", command=self.app.start_finding_process, state='disabled')
        # self.start_button.pack(side='left', pady=5)

        # ### Rename Button
        # self.rename_button = ttk.Button(self.top_area1, text="Renommer", command=self.open_rename_window)
        # self.rename_button.pack(side='left', padx=5, pady=5)

        # ### Status frame
        # self.status_frame = Frame(self.top_area1, bd=1, relief="flat")
        # self.status_frame.pack(side='bottom', fill='x', pady=5)
        # self.status_frame.grid_columnconfigure(0, weight=1)
        # self.status_frame.grid_columnconfigure(1, weight=3)
        # #### Status Label
        # self.status_label = ttk.Label(self.status_frame, text="Status: Idle")
        # self.status_label.grid(row=0, column=0, sticky='w')
        # #### Progress Bar
        # self.progress_bar = ttk.Progressbar(self.status_frame, maximum=100)
        # self.progress_bar.grid(row=0, column=1, sticky='ew')
        # style = ttk.Style()  # Style the progress bar
        # style.configure("TProgressbar", thickness=20, troughcolor='lightgray', background='blue')
        # self.progress_bar.config(style="TProgressbar")
        # #### Progress percentage label
        # self.progress_label = ttk.Label(self.status_frame, text="0%")
        # self.progress_label.grid(row=0, column=2, sticky='e')

        ## Top area 2: Settings
        self.top_area2 = ttk.LabelFrame(self.top_frame, text=" Actions: ")
        self.top_area2.pack(side='left', padx=5, pady=5, fill='both', expand=True)
        ### Threshold label & Entry
        self.threshold_label = ttk.Label(self.top_area2, text="Similarity Threshold (%):")
        self.threshold_label.grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.threshold_entry = ttk.Entry(self.top_area2)
        self.threshold_entry.insert(0, str(self.app.threshold))
        self.threshold_entry.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        ### Hash size label & Entry
        self.hash_size_label = ttk.Label(self.top_area2, text="Comparison Resolution:")
        self.hash_size_label.grid(row=0, column=2, padx=5, pady=5, sticky='e')
        self.hash_size_entry = ttk.Entry(self.top_area2)
        self.hash_size_entry.insert(0, str(self.app.hash_size))
        self.hash_size_entry.grid(row=0, column=3, padx=5, pady=5, sticky='w')
        ### Start Finding Similarity Button
        self.start_button = ttk.Button(self.top_area2, text="Start Finding Similarity", command=self.app.start_finding_process, state='disabled')
        self.start_button.grid(row=1, column=0, columnspan=2, padx=5, pady=5)
        ### Rename Button
        self.rename_button = ttk.Button(self.top_area2, text="Rename", command=self.open_rename_window, state='disabled')
        self.rename_button.grid(row=1, column=2, columnspan=2, padx=5, pady=5)
        ### Status frame
        self.status_frame = Frame(self.top_area2, bd=1, relief="flat")
        self.status_frame.grid(row=2, column=0, columnspan=3, padx=5, pady=5, sticky='ew')
        self.status_frame.grid_columnconfigure(0, weight=1)
        self.status_frame.grid_columnconfigure(1, weight=3)
        #### Status Label
        self.status_label = ttk.Label(self.status_frame, text="Status: Idle")
        self.status_label.grid(row=0, column=0, sticky='w')
        #### Progress Bar
        self.progress_bar = ttk.Progressbar(self.status_frame, maximum=100)
        self.progress_bar.grid(row=0, column=1, sticky='ew')
        style = ttk.Style()  # Style the progress bar
        style.configure("TProgressbar", thickness=20, troughcolor='lightgray', background='blue')
        self.progress_bar.config(style="TProgressbar")
        #### Progress percentage label
        self.progress_label = ttk.Label(self.status_frame, text="0%")
        self.progress_label.grid(row=0, column=2, sticky='e')

        ## Top Right area: Log
        self.top_right_frame = ttk.LabelFrame(self.top_frame, text=" Log: ")
        self.top_right_frame.pack(side='left', padx=5, pady=5, fill='both', expand=True)
        self.log_text = Text(self.top_right_frame, height=5, state='disabled', wrap='word', bg='lightgrey', font=("Helvetica", 9))
        self.log_text.pack(fill='both', expand=True)
        ### Configure tags for color and style
        self.log_text.tag_configure("normal", foreground="black")
        self.log_text.tag_configure("image_name", foreground="blue", font=font.Font(weight="bold"))
        ### Redirect standard output to the Text widget
        sys.stdout = self.TextRedirector(self.log_text, "stdout")
        sys.stderr = self.TextRedirector(self.log_text, "stderr")

        ## Help button in a new column to the right
        self.help_button = ttk.Button(self.top_frame, text="Help", command=self.open_help)
        self.help_button.pack(side='left', padx=15, pady=15)

        # Frame for images, centered below
        self.image_frame = ttk.Frame(self.main_frame, relief="flat")
        self.image_frame.pack(side='bottom', fill='both', expand=True)

        ## Row 0: Images
        self.image_label1 = ttk.Label(self.image_frame)
        self.image_label1.grid(row=0, column=0, padx=0, pady=5)
        self.image_label2 = ttk.Label(self.image_frame)
        self.image_label2.grid(row=0, column=2, padx=0, pady=5)
        ## Row 1: Images Names &
        self.image_name_label1 = ttk.Label(self.image_frame, font=("Helvetica", 10, "bold"), foreground="blue")
        self.image_name_label1.grid(row=1, column=0, padx=0, pady=5)
        self.info_label = ttk.Label(self.image_frame, text="")
        self.info_label.grid(row=1, column=0, columnspan=3, pady=5) # Use columnspan for not fix column 1 to large wit the text
        self.image_name_label2 = ttk.Label(self.image_frame, font=("Helvetica", 10, "bold"), foreground="blue")
        self.image_name_label2.grid(row=1, column=2, padx=0, pady=5)
        ## Row 2:  Buttons Archive & Skip with shortcut
        self.archive_button1 = ttk.Button(self.image_frame, text="Archive Image (◀)", command=lambda: self.set_archive_choice(self.current_image_path1))
        self.archive_button1.grid(row=2, column=0, pady=5)
        self.archive_button1.grid_remove()  # Hide the button at startup
        self.root.bind('<Left>', lambda event: self.set_archive_choice(self.current_image_path1))  # Keyboard shortcut Left arrow

        self.skip_button = ttk.Button(self.image_frame, text="Skip (▼)", command=self.skip_operation)
        self.skip_button.grid(row=2, column=1, pady=5)
        self.skip_button.grid_remove()  # Hide the button at startup
        self.root.bind('<Down>', lambda event: self.skip_operation())  # Keyboard shortcut Down arrow

        self.archive_button2 = ttk.Button(self.image_frame, text="Archive Image (▶)", command=lambda: self.set_archive_choice(self.current_image_path2))
        self.archive_button2.grid(row=2, column=2, pady=5)
        self.archive_button2.grid_remove()  # Hide the button at startup
        self.root.bind('<Right>', lambda event: self.set_archive_choice(self.current_image_path2))  # Keyboard shortcut Right arrow

        ## Row 3:  Buttons Open Images
        self.open_button = ttk.Button(self.image_frame, text="Open Images", command=self.open_images)
        self.open_button.grid(row=3, column=0, columnspan=3, padx=0, pady=5)
        self.open_button.grid_remove()  # Hide the button at startup

    def select_folder(self):
        """
        Opens a dialog to select the folder containing images.
        """
        try:
            self.app.image_folder = filedialog.askdirectory()
            if self.app.image_folder:
                self.folder_path_label.config(text=f"Folder selected: {self.app.image_folder}")
                self.start_button.config(state='normal')
                self.rename_button.config(state='normal')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to select folder: {e}")

    def select_rename_folder(self):
        """
        Selects the folder for renaming
        """
        folder = filedialog.askdirectory()
        if folder:
            self.rename_source_entry.delete(0, END)
            self.rename_source_entry.insert(0, folder)

    def show_images(self, image_path1, image_path2, similarity_score):
        """
        Displays two images side by side with their similarity score.

        Args:
            image_path1 (str): The path to the first image.
            image_path2 (str): The path to the second image.
            similarity_score (float): The similarity score between the two images, in percentage.

        Returns:
            str: The path of the selected image to be archived.
        """
        self.current_image_path1 = image_path1
        self.current_image_path2 = image_path2

        try:
            img1 = Image.open(image_path1)
            img2 = Image.open(image_path2)
        except Exception as e:
            print(f"Error opening images: {e}")
            messagebox.showerror("Error", f"Failed to open images: {e}")
            return None

        # Get the dimensions of the image frame
        frame_width = self.image_frame.winfo_width() // 2 - 20  # Half of the frame width minus padding
        frame_height = self.image_frame.winfo_height() - 60  # Full height minus padding and labels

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

        self.info_label.config(text=f"Similarity Score: {similarity_score:.2f}%")

        # Display buttons
        self.archive_button1.grid()
        self.archive_button2.grid()
        self.skip_button.grid()
        self.open_button.grid()

        self.choice_var = BooleanVar()
        self.root.wait_variable(self.choice_var)

        # Hide buttons
        # self.archive_button1.grid_remove()
        # self.archive_button2.grid_remove()
        # self.skip_button.grid_remove()
        # self.open_button.grid_remove()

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
            messagebox.showerror("Error", f"Failed to open images: {e}")

    def open_help(self):
        """
        Convertit le README.md en HTML et l'ouvre dans le navigateur par défaut
        """
        try:
            # Vérifier si le fichier README.md existe
            readme_path = os.path.abspath('README.md')
            if not os.path.exists(readme_path):
                messagebox.showerror("Erreur", "Le fichier README.md n'a pas été trouvé.")
                return

            # Lire le contenu du README.md
            with open(readme_path, 'r', encoding='utf-8') as f:
                markdown_content = f.read()

            # Convertir le markdown en HTML avec un style CSS amélioré
            html_content = f"""<!DOCTYPE html>
<html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                max-width: 900px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f8f9fa;
            }}
            h1 {{ 
                color: #2c3e50;
                border-bottom: 2px solid #eee;
                padding-bottom: 10px;
            }}
            h2 {{ 
                color: #34495e;
                margin-top: 30px;
            }}
            h3 {{ 
                color: #7f8c8d;
            }}
            code {{
                background-color: #f1f1f1;
                padding: 2px 4px;
                border-radius: 4px;
                font-family: Consolas, monospace;
            }}
            pre {{
                background-color: #f1f1f1;
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
            }}
            li {{
                margin: 5px 0;
                margin-left: 20px;
            }}
            ul, ol {{
                padding-left: 20px;
            }}
            .indent {{
                margin-left: 40px;
            }}
            img {{
                max-width: 100%;
                height: auto;
            }}
            blockquote {{
                border-left: 4px solid #ccc;
                margin: 0;
                padding-left: 16px;
                color: #666;
            }}
            p {{
                margin-left: 20px;
            }}
            h2 + p, h3 + p {{
                margin-left: 40px;
            }}
            h2 + ul, h3 + ul {{
                margin-left: 40px;
            }}
        </style>
    </head>
    <body>
        {markdown.markdown(markdown_content, extensions=['tables', 'fenced_code', 'sane_lists'])}
    </body>
</html>"""

            # Créer un fichier HTML temporaire
            temp_dir = os.path.join(os.path.dirname(readme_path), 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            temp_html = os.path.join(temp_dir, 'help.html')
            
            with open(temp_html, 'w', encoding='utf-8') as f:
                f.write(html_content)

            # Ouvrir le fichier HTML dans le navigateur
            if sys.platform == "win32":
                os.startfile(temp_html)
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.run([opener, temp_html])

        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'ouvrir l'aide: {e}")

    def set_fullscreen(self):
        """
        Configures the window to fullscreen mode.
        """
        try:
            self.root.state('zoomed')
            self.root.bind("<Escape>", self.exit_fullscreen)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to set fullscreen: {e}")

    def exit_fullscreen(self, event=None):
        """
        Exits fullscreen mode.

        Args:
            event: The triggering event (default is None).
        """
        try:
            self.root.attributes('-fullscreen', False)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to exit fullscreen: {e}")

    class TextRedirector:
        """
        Redirects standard output to a Text widget.

        Attributes:
            widget (Text): The Text widget to redirect output to.
            tag (str): The tag to use for the redirected text.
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
                    self.widget.insert(END, parts[1].split(": Similarity Score")[1], (self.tag,))
                elif "Moving similar image" in str:
                    parts = str.split("Moving similar image to archive_PhotoTwin: ")
                    self.widget.insert(END, parts[0], (self.tag,))
                    # Extract only the file name
                    image_name = os.path.basename(parts[1])
                    self.widget.insert(END, image_name, ("image_name",))
                else:
                    self.widget.insert(END, str, (self.tag,))
                self.widget.see(END)
                self.widget.config(state='disabled')
            except Exception as e:
                print(f"Error redirecting text: {e}")

        def flush(self):
            """
            Flushes the text redirector buffer.
            """
            pass

class ImageRenamer:
    """Class for managing image renaming based on their shooting date"""

    @staticmethod
    def get_image_date(image_path):
        """Retrieves the shooting date from EXIF metadata"""
        try:
            with open(image_path, 'rb') as f:
                tags = exifread.process_file(f, stop_tag='EXIF DateTimeOriginal')
                if 'EXIF DateTimeOriginal' in tags:
                    date_str = str(tags['EXIF DateTimeOriginal'])
                    return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
        except Exception:
            # If no EXIF date, use the file's modification date
            return datetime.fromtimestamp(os.path.getmtime(image_path))
        return None

    @staticmethod
    def rename_image(image_path, suffix=""):
        """Renames the image with the shooting date and an optional suffix"""
        date = ImageRenamer.get_image_date(image_path)
        if not date:
            return False, "Unable to retrieve the image date"

        # Create the new filename
        base_name = date.strftime('%Y-%m-%d_%H-%M')
        if suffix:
            base_name += f"_{suffix}"

        # Get the original file extension
        _, ext = os.path.splitext(image_path)

        # Check if the file already exists and add a number if necessary
        counter = 0
        while True:
            if counter == 0:
                new_name = f"{base_name}{ext}"
            else:
                new_name = f"{base_name}_{counter}{ext}"

            new_path = os.path.join(os.path.dirname(image_path), new_name)
            if not os.path.exists(new_path):
                break
            counter += 1

        try:
            os.rename(image_path, new_path)
            return True, new_path
        except Exception as e:
            return False, f"Error renaming: {str(e)}"

    @staticmethod
    def rename_folder(folder_path, suffix=""):
        """Renames all images in a folder"""
        results = []
        for filename in os.listdir(folder_path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                image_path = os.path.join(folder_path, filename)
                success, message = ImageRenamer.rename_image(image_path, suffix)
                results.append((filename, success, message))
        return results

def main():
    """
    Main entry point of the application.
    """
    try:
        # root = Tk()
        root = ThemedTk(theme="radiance")  # use ttkthemes librairies
        app = PhotoTwinApp(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    freeze_support() # Needed to fix Pyinstaller packaging when app use multiprocessing librairie
    main()
