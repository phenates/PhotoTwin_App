#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PhotoTwinApp v0.6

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

import os
import sys
import shutil
import webbrowser
# import cv2
# import numpy as np
from tkinter import Tk, Label, Button, Frame, LabelFrame, filedialog, messagebox, ttk, BooleanVar, Text, END, font, Entry, Toplevel
from PIL import Image, ImageTk
import subprocess
from multiprocessing import Pool, Manager, freeze_support
import imagehash

# Constants
VERSION = "v0.6"
DEFAULT_THRESHOLD = 95.0  # Adjusted threshold for normalized similarity score in percentage
DEFAULT_HASH_SIZE = 8  # Default resolution size
DEFAULT_DISPLAY_RESIZE_DIM = 550  # Default display resize dimension
WELCOME_TEXT = """
    !!! Welcome to the PhotoTwin application !!!

    PhotoTwin is designed to help you identify and manage duplicate or highly similar images, and move them to a dedicated archive folder.

    Please use Help button before using this app...
"""
HELP_TEXT = """ Texte d'aide """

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
        self.threshold = DEFAULT_THRESHOLD
        self.hash_size = DEFAULT_HASH_SIZE
        self.display_resize_dim = DEFAULT_DISPLAY_RESIZE_DIM
        self.required_libraries = {
            # "cv2": "opencv-python",
            # "numpy": "numpy",
            "PIL": "Pillow",
            "tkinter": "tk",  # tkinter is usually included with Python, but can be checked
            "imagehash": "ImageHash",
            "subprocess": "subprocess",  # subprocess is part of the standard library
            "multiprocessing": "multiprocessing",  # multiprocessing is part of the standard library
            "os": "os",  # os is part of the standard library
            "sys": "sys",  # sys is part of the standard library
            "shutil": "shutil",  # shutil is part of the standard library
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
        print("Cleaning up resources...")
        self.hash_cache.clear()  # Clear the shared hash cache
        self.image_hashes.clear()  # Clear the image hashes dictionary
        self.root.destroy()  # Destroy the main window

    def check_libraries(self):
        """
        Checks if all required libraries are installed.
        """
        missing_libraries = []
        for library, package in self.required_libraries.items():
            try:
                if library == "cv2":
                    import cv2
                elif library == "numpy":
                    import numpy
                elif library == "PIL":
                    from PIL import Image
                elif library == "imagehash":
                    import imagehash
                elif library == "tkinter":
                    import tkinter
                # No need to import standard library modules
            except ImportError:
                if package not in ["os", "sys", "shutil", "subprocess", "multiprocessing"]:
                    missing_libraries.append(package)

        if missing_libraries:
            messagebox.showerror("Missing Libraries", f"The following libraries are missing: {', '.join(missing_libraries)}\nTo install them, run the following command:\npip install {' '.join(missing_libraries)}")
            sys.exit(1)

    def start_finding_process(self):
        """
        Starts the process of similarity search.
        """
        self.ui_manager.status_label.config(text="Processing images...")
        self.image_hashes = {}
        self.find_and_move_process()

    def find_and_move_process(self):
        """
        Finds and moves duplicate images in the selected folder.
        """
        # Update the threshold and hash size with the user-entered values
        try:
            self.threshold = float(self.ui_manager.threshold_entry.get())
            self.hash_size = int(self.ui_manager.hash_size_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numbers for the threshold and hash size.")
            return

        image_paths = [os.path.join(self.image_folder, f) for f in os.listdir(self.image_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        total_images = len(image_paths)
        self.ui_manager.progress_bar.config(mode='determinate', maximum=total_images)
        self.ui_manager.progress_bar.stop()
        progress = 0

        try:
            self.image_hashes = self.image_processor.process_images_in_parallel(image_paths, self.hash_size)
            compared_pairs = set()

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

                progress += 1
                self.ui_manager.progress_bar['value'] = progress
                percentage = (progress / total_images) * 100
                self.ui_manager.progress_label.config(text=f"{percentage:.2f}%")
                self.ui_manager.status_label.config(text=f"Processing image {progress}/{total_images}")
                self.root.update_idletasks()

        except Exception as e:
            print(f"Error processing images in folder: {e}")

        self.ui_manager.status_label.config(text="Similarity search completed.")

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
        with Pool() as pool:
            hashes = pool.starmap(self.calculate_image_hash, [(path, hash_size) for path in image_paths])
        return dict(hashes)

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
        shutil.move(src, dest)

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

    def setup_ui(self):
        """
        Sets up the user interface of the application.
        """
        # Main frame: contain all widgets
        self.main_frame = Frame(self.root)
        self.main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        # Top Frame: contain three side-by-side areas
        self.top_frame = Frame(self.main_frame, bd=1, relief="flat")
        self.top_frame.pack(side='top', fill='x', pady=5)

        ## Top Left area: for buttons and status
        self.top_left_frame = LabelFrame(self.top_frame, bd=1, relief="solid", text="Controls")
        self.top_left_frame.pack(side='left', padx=5, pady=5, fill='both', expand=True)

        self.select_button = Button(self.top_left_frame, text="Select Image Folder", command=self.select_folder)
        self.select_button.pack(pady=5)

        self.folder_path_label = Label(self.top_left_frame, text="No folder selected")
        self.folder_path_label.pack(pady=5)

        self.start_button = Button(self.top_left_frame, text="Start Finding Similarity", command=self.app.start_finding_process, state='disabled')
        self.start_button.pack(pady=5)

        ### Status frame
        self.status_frame = Frame(self.top_left_frame, bd=1, relief="flat")
        self.status_frame.pack(side='bottom', fill='x', pady=5)

        self.status_frame.grid_columnconfigure(0, weight=1)
        self.status_frame.grid_columnconfigure(1, weight=3)

        self.status_label = Label(self.status_frame, text="Status: Idle")
        self.status_label.grid(row=0, column=0, sticky='w')

        self.progress_bar = ttk.Progressbar(self.status_frame, maximum=100)
        self.progress_bar.grid(row=0, column=1, sticky='ew')

        # Add a label to display the progress percentage
        self.progress_label = Label(self.status_frame, text="0%")
        self.progress_label.grid(row=0, column=2, sticky='e')

        # Style the progress bar
        style = ttk.Style()
        style.configure("TProgressbar", thickness=20, troughcolor='lightgray', background='blue')
        self.progress_bar.config(style="TProgressbar")


        ## Top Middle area: for threshold and hash size input
        self.top_middle_frame = LabelFrame(self.top_frame, bd=1, relief="solid", text="Settings")
        self.top_middle_frame.pack(side='left', padx=5, pady=5, fill='both', expand=True)

        self.threshold_label = Label(self.top_middle_frame, text="Similarity Threshold (%):")
        self.threshold_label.grid(row=0, column=0, padx=5, pady=5, sticky='e')

        self.threshold_entry = Entry(self.top_middle_frame)
        self.threshold_entry.insert(0, str(self.app.threshold))
        self.threshold_entry.grid(row=0, column=1, padx=5, pady=5, sticky='w')

        self.hash_size_label = Label(self.top_middle_frame, text="Comparison Resolution:")
        self.hash_size_label.grid(row=1, column=0, padx=5, pady=5, sticky='e')

        self.hash_size_entry = Entry(self.top_middle_frame)
        self.hash_size_entry.insert(0, str(self.app.hash_size))
        self.hash_size_entry.grid(row=1, column=1, padx=5, pady=5, sticky='w')

        self.resize_dim_label = Label(self.top_middle_frame, text="Image Display Dim.:")
        self.resize_dim_label.grid(row=2, column=0, padx=5, pady=5, sticky='e')

        self.resize_dim_entry = Entry(self.top_middle_frame)
        self.resize_dim_entry.insert(0, str(self.app.display_resize_dim))
        self.resize_dim_entry.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        ## Top Right area: for log
        self.top_right_frame = LabelFrame(self.top_frame, bd=1, relief="solid", text="Log")
        self.top_right_frame.pack(side='right', padx=5, pady=5, fill='both', expand=True)
        self.log_text = Text(self.top_right_frame, height=5, state='disabled', wrap='word', bg='lightgrey', font=("Helvetica", 10))
        self.log_text.pack(fill='both', expand=True)
        ### Configure tags for color and style
        self.log_text.tag_configure("normal", foreground="black")
        self.log_text.tag_configure("image_name", foreground="blue", font=font.Font(weight="bold"))
        ### Redirect standard output to the Text widget
        sys.stdout = self.TextRedirector(self.log_text, "stdout")
        sys.stderr = self.TextRedirector(self.log_text, "stderr")

        ## Help button in a new column to the right
        self.help_button = Button(self.top_frame, text="Help", command=self.open_help)
        self.help_button.pack(side='right', padx=5, pady=5)

        # Frame for images, centered below
        self.image_frame = Frame(self.main_frame, bd=2, relief="solid")
        self.image_frame.pack(side='bottom', fill='both', expand=True)
        
        self.image_label1 = Label(self.image_frame)
        self.image_label1.grid(row=0, column=0, padx=10, pady=10)

        self.image_label2 = Label(self.image_frame)
        self.image_label2.grid(row=0, column=2, padx=10, pady=10)

        self.image_name_label1 = Label(self.image_frame, font=("Helvetica", 10, "bold"), fg="blue")
        self.image_name_label1.grid(row=1, column=0, padx=10, pady=5)

        self.info_label = Label(self.image_frame, text="")
        self.info_label.grid(row=1, column=0, columnspan=3, pady=10)

        self.image_name_label2 = Label(self.image_frame, font=("Helvetica", 10, "bold"), fg="blue")
        self.image_name_label2.grid(row=1, column=2, padx=10, pady=5)

        # Add keyboard shortcuts for buttons
        self.archive_button1 = Button(self.image_frame, text="Archive Image", command=lambda: self.set_archive_choice(self.current_image_path1), state='disabled')
        self.archive_button1.grid(row=2, column=0, pady=10)
        self.root.bind('<Left>', lambda event: self.set_archive_choice(self.current_image_path1))  # Raccourci clavier Flèche gauche

        self.skip_button = Button(self.image_frame, text="Skip", command=self.skip_operation, state='disabled')
        self.skip_button.grid(row=2, column=1, pady=10)
        self.root.bind('<Down>', lambda event: self.skip_operation())  # Raccourci clavier Flèche bas

        self.archive_button2 = Button(self.image_frame, text="Archive Image", command=lambda: self.set_archive_choice(self.current_image_path2), state='disabled')
        self.archive_button2.grid(row=2, column=2, pady=10)
        self.root.bind('<Right>', lambda event: self.set_archive_choice(self.current_image_path2))  # Raccourci clavier Flèche droite

        # Add button to open images
        self.open_button = Button(self.image_frame, text="Open Images", command=self.open_images, state='disabled')
        self.open_button.grid(row=3, column=0, columnspan=3, pady=10)

        # # Bottom Frame: contain status label and progress bar
        # self.bottom_frame = Frame(self.main_frame, bd=1, relief="solid")
        # self.bottom_frame.pack(side='bottom', fill='x', pady=5)

        # ## Configure grid layout with weights: 1/4 - 3/4
        # self.bottom_frame.grid_columnconfigure(0, weight=1)
        # self.bottom_frame.grid_columnconfigure(1, weight=3)

        # self.status_label = Label(self.bottom_frame, text="Status: Idle")
        # self.status_label.grid(row=0, column=0, sticky='w')

        # self.progress_bar = ttk.Progressbar(self.bottom_frame, maximum=100)
        # self.progress_bar.grid(row=0, column=1, sticky='ew')

        # # Add a label to display the progress percentage
        # self.progress_label = Label(self.bottom_frame, text="0%")
        # self.progress_label.grid(row=0, column=2, sticky='e')

        # # Style the progress bar
        # style = ttk.Style()
        # style.configure("TProgressbar", thickness=20, troughcolor='lightgray', background='blue')
        # self.progress_bar.config(style="TProgressbar")

        

    def select_folder(self):
        """
        Opens a dialog to select the folder containing images.
        """
        self.app.image_folder = filedialog.askdirectory()
        if self.app.image_folder:
            self.folder_path_label.config(text=f"Folder selected: {self.app.image_folder}")
            self.start_button.config(state='normal')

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

        self.archive_button1.config(state='normal')
        self.archive_button2.config(state='normal')
        self.skip_button.config(state='normal')
        self.open_button.config(state='normal')

        self.choice_var = BooleanVar()
        self.root.wait_variable(self.choice_var)

        self.archive_button1.config(state='disabled')
        self.archive_button2.config(state='disabled')
        self.skip_button.config(state='disabled')
        self.open_button.config(state='disabled')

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
        if sys.platform == "win32":
            os.startfile(self.current_image_path1)
            os.startfile(self.current_image_path2)
        else:
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.run([opener, self.current_image_path1])
            subprocess.run([opener, self.current_image_path2])

    def open_help(self):
        """
        Opens a new window displaying the help text.
        """
        help_window = Toplevel(self.root)
        help_window.title("PhotoTwin Help")

        help_text = Text(help_window, wrap='word', height=20, width=80)
        help_text.insert(END, HELP_TEXT)
        help_text.config(state='disabled')
        help_text.pack(padx=10, pady=10)

    def set_fullscreen(self):
        """
        Configures the window to fullscreen mode.
        """
        self.root.state('zoomed')
        self.root.bind("<Escape>", self.exit_fullscreen)

    def exit_fullscreen(self, event=None):
        """
        Exits fullscreen mode.

        Args:
            event: The triggering event (default is None).
        """
        self.root.attributes('-fullscreen', False)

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

        def flush(self):
            """
            Flushes the text redirector buffer.
            """
            pass

def main():
    """
    Main entry point of the application.
    """
    root = Tk()
    app = PhotoTwinApp(root)
    root.mainloop()

if __name__ == "__main__":
    
    # Pyinstaller fix
    freeze_support()
    
    main()
