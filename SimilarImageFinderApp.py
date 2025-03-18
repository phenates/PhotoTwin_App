#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SimilarImageFinderApp v 0.2

Description:
This script is a PyQt5 application that allows finding similar images in a given folder.
It uses image hashes to compare images and moves duplicates to a backup folder.

Features:
- Select an image folder via a graphical interface.
- Calculate image hashes for comparison.
- Display similar images and ask the user to choose which one to move.
- Move duplicate images to a backup folder.

Dependencies:
- OpenCV (cv2)
- NumPy
- Pillow

@author: phenates
License: [License type, if applicable]
"""

import os
import sys
import shutil
import cv2
import numpy as np
from tkinter import Tk, Label, Button, Frame, LabelFrame, filedialog, messagebox, ttk, BooleanVar, Text, END, font, Entry
from PIL import Image, ImageTk

class SimilarImageFinderApp:
    """
    Main class for the SimilarImageFinderApp application.

    Attributes:
        root (Tk): The main window of the application.
        threshold (int): The similarity threshold for detecting duplicates.
        required_libraries (dict): The libraries required for the application.
        image_folder (str): The path to the folder containing images.
        image_hashes (dict): A dictionary to store image hashes.
    """

    def __init__(self, root):
        """
        Initializes the application with default settings and sets up the user interface.

        Args:
            root (Tk): The main window of the application.
        """
        self.root = root
        self.root.title("Image Similar Finder")
        self.threshold = 15
        self.required_libraries = {
            "cv2": "opencv-python",
            "numpy": "numpy", 
            "PIL": "Pillow"
        }
        self.image_folder = ""
        self.image_hashes = {}

        self.check_libraries()
        self.setup_ui()
        self.set_fullscreen()  # Call the method to set fullscreen

        print(f"""
            Welcome to the Image Duplicate Finder application!\n 
            This application allows you to find and manage duplicate images in a folder.
            Select a folder containing your images, and the application will calculate duplicates based on a similarity threshold.
            You can then choose to move the duplicates to a backup folder.""")

    def set_fullscreen(self):
        """
        Configures the window to fullscreen mode.
        """
        # self.root.attributes('-fullscreen', True)
        self.root.state('zoomed')
        self.root.bind("<Escape>", self.exit_fullscreen)

    def exit_fullscreen(self, event=None):
        """
        Exits fullscreen mode.

        Args:
            event: The triggering event (default is None).
        """
        self.root.attributes('-fullscreen', False)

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
            except ImportError:
                missing_libraries.append(package)

        if missing_libraries:
            messagebox.showerror("Missing Libraries", f"The following libraries are missing: {', '.join(missing_libraries)}\nTo install them, run the following command:\npip install {' '.join(missing_libraries)}")
            sys.exit(1)

    def setup_ui(self):
        """
        Sets up the user interface of the application.
        """
        # Main frame: contain all widgets
        self.main_frame = Frame(self.root)
        self.main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        # Top Frame: contain two side-by-side areas
        self.top_frame = Frame(self.main_frame, bd=1, relief="flat")
        self.top_frame.pack(side='top', fill='x', pady=5)

        ## Top Left area: for buttons and progress bar
        self.top_left_frame = LabelFrame(self.top_frame, bd=1, relief="solid", text="Controls")
        self.top_left_frame.pack(side='left', padx=5, pady=5, fill='both', expand=True)

        self.select_button = Button(self.top_left_frame, text="Select Image Folder", command=self.select_folder)
        self.select_button.pack(pady=5)

        self.start_button = Button(self.top_left_frame, text="Start Finding Duplicates", command=self.start_finding_duplicates, state='disabled')
        self.start_button.pack(pady=5)

        self.status_label = Label(self.top_left_frame, text="Status: Idle")
        self.status_label.pack(pady=5)

        self.progress_bar = ttk.Progressbar(self.top_left_frame, maximum=100, length=300)
        self.progress_bar.pack(pady=5)

        ### Input field for threshold
        self.threshold_label = Label(self.top_left_frame, text="Threshold:")
        self.threshold_label.pack(pady=5)

        self.threshold_entry = Entry(self.top_left_frame)
        self.threshold_entry.insert(0, str(self.threshold))
        self.threshold_entry.pack(pady=5)

        ## Top Right area: for log
        self.top_right_frame = Frame(self.top_frame, bd=1, relief="solid")
        self.top_right_frame.pack(side='right', padx=5, pady=5, fill='both', expand=True)

        self.log_text = Text(self.top_right_frame, height=5, state='disabled', wrap='word', bg='lightgrey', font=("Helvetica", 10))
        self.log_text.pack(fill='both', expand=True)

        ### Configure tags for color and style
        self.log_text.tag_configure("normal", foreground="black")
        self.log_text.tag_configure("image_name", foreground="blue", font=font.Font(weight="bold"))

        ### Redirect standard output to the Text widget
        sys.stdout = self.TextRedirector(self.log_text, "stdout")
        sys.stderr = self.TextRedirector(self.log_text, "stderr")

        # Frame for images, centered below
        self.image_frame = Frame(self.main_frame, bd=2, relief="groove")
        self.image_frame.place(relx=0.5, rely=0.55, anchor="center")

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

        self.choice_button1 = Button(self.image_frame, text="Move This Image", command=lambda: self.set_choice(self.current_image_path1), state='disabled')
        self.choice_button1.grid(row=2, column=0, pady=10)

        self.cancel_button = Button(self.image_frame, text="Cancel", command=self.cancel_operation, state='disabled')
        self.cancel_button.grid(row=2, column=1, pady=10)

        self.choice_button2 = Button(self.image_frame, text="Move This Image", command=lambda: self.set_choice(self.current_image_path2), state='disabled')
        self.choice_button2.grid(row=2, column=2, pady=10)

       # Bottom Frame: contain status label and progress bar
        self.bottom_frame = Frame(self.main_frame, bd=1, relief="solid")
        self.bottom_frame.pack(side='bottom', fill='x', pady=5)

        ## Configure grid layout with weights: 1/4 - 3/4
        self.bottom_frame.grid_columnconfigure(0, weight=1)
        self.bottom_frame.grid_columnconfigure(1, weight=3)

        self.status_label = Label(self.bottom_frame, text="Status: Idle")
        self.status_label.grid(row=0, column=0, sticky='w')

        self.progress_bar = ttk.Progressbar(self.bottom_frame, maximum=100)
        self.progress_bar.grid(row=0, column=1, sticky='ew')

       
    def select_folder(self):
        """
        Opens a dialog to select the folder containing images.
        """
        self.image_folder = filedialog.askdirectory()
        if self.image_folder:
            self.status_label.config(text=f"Folder selected: {self.image_folder}")
            self.start_button.config(state='normal')

    @staticmethod
    def calculate_image_hash(image_path):
        """
        Calculates the hash of a given image.

        Args:
            image_path (str): The path to the image.

        Returns:
            np.ndarray: The hash of the image.
        """
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Unable to read image at {image_path}")
            resized = cv2.resize(image, (8, 8), interpolation=cv2.INTER_AREA)
            gray_image = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
            avg = gray_image.mean()
            binary_image = 1 * (gray_image > avg)
            return binary_image
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")
            return None

    @staticmethod
    def hamming_distance(hash1, hash2):
        """
        Calculates the Hamming distance between two image hashes.

        Args:
            hash1 (np.ndarray): The first hash.
            hash2 (np.ndarray): The second hash.

        Returns:
            int: The Hamming distance.
        """
        try:
            return np.count_nonzero(hash1 != hash2)
        except Exception as e:
            print(f"Error calculating Hamming distance: {e}")
            return float('inf')

    def show_images(self, image_path1, image_path2, distance):
        """
        Displays two images side by side with their Hamming distance.

        Args:
            image_path1 (str): The path to the first image.
            image_path2 (str): The path to the second image.
            distance (int): The Hamming distance between the two images.

        Returns:
            str: The path of the selected image to be moved.
        """
        self.current_image_path1 = image_path1
        self.current_image_path2 = image_path2

        try:
            img1 = Image.open(image_path1)
            img2 = Image.open(image_path2)
        except Exception as e:
            print(f"Error opening images: {e}")
            return None

        img1 = img1.resize((400, 400), Image.LANCZOS)
        img2 = img2.resize((400, 400), Image.LANCZOS)

        self.img1_tk = ImageTk.PhotoImage(img1)
        self.img2_tk = ImageTk.PhotoImage(img2)

        self.image_label1.config(image=self.img1_tk)
        self.image_label2.config(image=self.img2_tk)

        # Update labels with image names
        self.image_name_label1.config(text=os.path.basename(image_path1))
        self.image_name_label2.config(text=os.path.basename(image_path2))

        self.info_label.config(text=f"Hamming Distance: {distance}")

        self.choice_button1.config(state='normal')
        self.choice_button2.config(state='normal')
        self.cancel_button.config(state='normal')

        self.choice_var = BooleanVar()
        self.root.wait_variable(self.choice_var)

        self.choice_button1.config(state='disabled')
        self.choice_button2.config(state='disabled')
        self.cancel_button.config(state='disabled')

        return self.choice

    def set_choice(self, selected_image_path):
        """
        Sets the selected image to be moved.

        Args:
            selected_image_path (str): The path to the selected image.
        """
        self.choice = selected_image_path
        self.choice_var.set(True)

    def cancel_operation(self):
        """
        Cancels the current operation.
        """
        self.choice = None
        self.choice_var.set(True)

    def find_and_move_duplicates(self):
        """
        Finds and moves duplicate images in the selected folder.
        """
        # Update the threshold with the user-entered value
        try:
            self.threshold = int(self.threshold_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Threshold", "Please enter a valid integer for the threshold.")
            return

        backup_folder = os.path.join(self.image_folder, 'backup')
        os.makedirs(backup_folder, exist_ok=True)

        total_images = len([f for f in os.listdir(self.image_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
        self.progress_bar['maximum'] = total_images
        progress = 0

        try:
            for filename in os.listdir(self.image_folder):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    image_path = os.path.join(self.image_folder, filename)
                    image_hash = self.calculate_image_hash(image_path)

                    if image_hash is None:
                        continue

                    duplicate = False
                    for existing_filename, existing_hash in self.image_hashes.items():
                        distance = self.hamming_distance(image_hash, existing_hash)
                        print(f"Comparing {filename} with {existing_filename}: Hamming Distance = {distance}")
                        if distance <= self.threshold:
                            self.choice = None
                            choice = self.show_images(image_path, os.path.join(self.image_folder, existing_filename), distance)

                            if choice is None:
                                self.status_label.config(text="Operation canceled. No files will be moved.")
                                break
                                # return
                            else:
                                file_to_move = choice

                            move_confirmation = messagebox.askyesno("Confirmation", f"Do you want to move the selected image to the backup folder?")
                            if move_confirmation:
                                try:
                                    backup_path = os.path.join(backup_folder, os.path.basename(file_to_move))
                                    print(f"Moving duplicate image to backup: {os.path.basename(file_to_move)}")
                                    shutil.move(file_to_move, backup_path)
                                    duplicate = True
                                except Exception as e:
                                    print(f"Error moving file {os.path.basename(file_to_move)} to backup: {e}")

                            break

                    if not duplicate:
                        self.image_hashes[filename] = image_hash

                progress += 1
                self.progress_bar['value'] = progress
                self.root.update_idletasks()

        except Exception as e:
            print(f"Error processing images in folder: {e}")

        self.status_label.config(text="Duplicate search completed.")

    def start_finding_duplicates(self):
        """
        Starts the process of finding duplicates.
        """
        self.status_label.config(text="Processing images...")
        self.image_hashes = {}
        self.find_and_move_duplicates()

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
                self.widget.insert(END, "Comparing", (self.tag,))
                image_names_part = parts[1].split(": Hamming Distance")[0]
                image_names = image_names_part.split(" with ")
                self.widget.insert(END, image_names[0], ("image_name",))
                self.widget.insert(END, " with ", (self.tag,))
                self.widget.insert(END, image_names[1], ("image_name",))
                self.widget.insert(END, ": Hamming Distance", (self.tag,))
                self.widget.insert(END, parts[1].split(": Hamming Distance")[1], (self.tag,))
            elif "Moving duplicate image" in str:
                parts = str.split("Moving duplicate image to backup: ")
                self.widget.insert(END, parts[0], (self.tag,))
                self.widget.insert(END, parts[1], ("image_name",))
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
    app = SimilarImageFinderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
