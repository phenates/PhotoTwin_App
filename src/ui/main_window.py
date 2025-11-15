#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main Window UI Manager for PhotoTwin Application

Manages the main window UI components and user interactions.
"""

import os
import sys
import subprocess
import markdown
from tkinter import Frame, Text, END, BooleanVar, filedialog, messagebox, font
from tkinter import ttk
from PIL import Image, ImageTk

from src.ui.rename_window import RenameWindow
from src.utils.metadata_viewer import MetadataViewer


class UIManager:
    """
    Class for managing the user interface.
    """

    def __init__(self, root, app, preferences=None):
        """
        Initializes the UI manager.

        Args:
            root (Tk): The main window of the application.
            app (PhotoTwinApp): The main application instance.
            preferences (UserPreferences): User preferences to restore UI state.
        """
        self.root = root
        self.app = app
        self.preferences = preferences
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
        # Main frame: contain all widgets
        self.main_frame = Frame(self.root)
        self.main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        # Top Frame: contain four side-by-side areas
        self.top_frame = Frame(self.main_frame, bd=1, relief="flat")
        self.top_frame.pack(side='top', fill='x', pady=5)

        # Top frame area 1: Folder buttons and path label
        self.top_area1 = ttk.LabelFrame(self.top_frame, text=" Folder: ")
        self.top_area1.pack(side='left', padx=5, pady=5, fill='both', expand=True)

        # Folder Button & Path label
        self.select_button = ttk.Button(
            self.top_area1,
            text="Select Image Folder",
            command=self.select_folder
        )
        self.select_button.pack(pady=5)
        self.folder_path_label = ttk.Label(
            self.top_area1,
            text="No folder selected",
            wraplength=250
        )
        self.folder_path_label.pack(padx=5, pady=5)

        # Top area 2: Settings
        self.top_area2 = ttk.LabelFrame(self.top_frame, text=" Actions: ")
        self.top_area2.pack(side='left', padx=5, pady=5, fill='both', expand=True)

        # Threshold label & Entry
        self.threshold_label = ttk.Label(self.top_area2, text="Similarity Threshold (%):")
        self.threshold_label.grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.threshold_entry = ttk.Entry(self.top_area2)
        self.threshold_entry.insert(0, str(self.app.threshold))
        self.threshold_entry.grid(row=0, column=1, padx=5, pady=5, sticky='w')

        # Hash size label & Entry
        self.hash_size_label = ttk.Label(self.top_area2, text="Comparison Resolution:")
        self.hash_size_label.grid(row=0, column=2, padx=5, pady=5, sticky='e')
        self.hash_size_entry = ttk.Entry(self.top_area2)
        self.hash_size_entry.insert(0, str(self.app.hash_size))
        self.hash_size_entry.grid(row=0, column=3, padx=5, pady=5, sticky='w')

        # Start Finding Similarity Button
        self.start_button = ttk.Button(
            self.top_area2,
            text="Start Finding Similarity",
            command=self.app.start_finding_process,
            state='disabled'
        )
        self.start_button.grid(row=1, column=0, padx=5, pady=5)

        # Stop Button
        self.stop_button = ttk.Button(
            self.top_area2,
            text="Stop",
            command=self.app.stop_finding_process,
            state='disabled'
        )
        self.stop_button.grid(row=1, column=1, padx=5, pady=5)

        # Rename Button
        self.rename_button = ttk.Button(
            self.top_area2,
            text="Rename",
            command=self.open_rename_window,
            state='disabled'
        )
        self.rename_button.grid(row=1, column=2, columnspan=2, padx=5, pady=5)

        # Status frame
        self.status_frame = Frame(self.top_area2, bd=1, relief="flat")
        self.status_frame.grid(row=2, column=0, columnspan=3, padx=5, pady=5, sticky='ew')
        self.status_frame.grid_columnconfigure(0, weight=1)
        self.status_frame.grid_columnconfigure(1, weight=3)

        # Status Label
        self.status_label = ttk.Label(self.status_frame, text="Status: Idle")
        self.status_label.grid(row=0, column=0, sticky='w')

        # Progress Bar
        self.progress_bar = ttk.Progressbar(self.status_frame, maximum=100)
        self.progress_bar.grid(row=0, column=1, sticky='ew')
        style = ttk.Style()
        style.configure(
            "TProgressbar",
            thickness=20,
            troughcolor='lightgray',
            background='blue'
        )
        self.progress_bar.config(style="TProgressbar")

        # Progress percentage label
        self.progress_label = ttk.Label(self.status_frame, text="0%")
        self.progress_label.grid(row=0, column=2, sticky='e')

        # Top area 3: Log
        self.top_right_frame = ttk.LabelFrame(self.top_frame, text=" Log: ")
        self.top_right_frame.pack(side='left', padx=5, pady=5, fill='both', expand=True)
        self.log_text = Text(
            self.top_right_frame,
            height=5,
            state='disabled',
            wrap='word',
            bg='lightgrey',
            font=("Helvetica", 9)
        )
        self.log_text.pack(fill='both', expand=True)

        # Configure tags for color and style
        self.log_text.tag_configure("normal", foreground="black")
        self.log_text.tag_configure(
            "image_name",
            foreground="blue",
            font=font.Font(weight="bold")
        )

        # Redirect standard output to the Text widget
        sys.stdout = self.TextRedirector(self.log_text, "stdout")
        sys.stderr = self.TextRedirector(self.log_text, "stderr")

        # Top area 4: Help button
        self.help_button = ttk.Button(self.top_frame, text="Help", command=self.open_help)
        self.help_button.pack(side='left', padx=15, pady=15)

        # Images Frame
        self.image_frame = ttk.Frame(self.main_frame, relief="flat")
        self.image_frame.pack(side='bottom', fill='both', expand=True)

        # Row 0: Images
        self.image_label1 = ttk.Label(self.image_frame)
        self.image_label1.grid(row=0, column=0, padx=0, pady=5)
        self.image_label2 = ttk.Label(self.image_frame)
        self.image_label2.grid(row=0, column=2, padx=0, pady=5)

        # Row 1: Images Names
        self.image_name_label1 = ttk.Label(
            self.image_frame,
            font=("Helvetica", 10, "bold"),
            foreground="blue"
        )
        self.image_name_label1.grid(row=1, column=0, padx=0, pady=5)
        self.info_label = ttk.Label(self.image_frame, text="")
        self.info_label.grid(row=1, column=0, columnspan=3, pady=5)
        self.image_name_label2 = ttk.Label(
            self.image_frame,
            font=("Helvetica", 10, "bold"),
            foreground="blue"
        )
        self.image_name_label2.grid(row=1, column=2, padx=0, pady=5)

        # Row 2: Buttons Archive & Skip with shortcut
        self.archive_button1 = ttk.Button(
            self.image_frame,
            text="Archive Image (◀)",
            command=lambda: self.set_archive_choice(self.current_image_path1)
        )
        self.archive_button1.grid(row=2, column=0, pady=5)
        self.archive_button1.grid_remove()
        self.root.bind(
            '<Left>',
            lambda event: self.set_archive_choice(self.current_image_path1)
        )

        self.skip_button = ttk.Button(
            self.image_frame,
            text="Skip (▼)",
            command=self.skip_operation
        )
        self.skip_button.grid(row=2, column=1, pady=5)
        self.skip_button.grid_remove()
        self.root.bind('<Down>', lambda event: self.skip_operation())

        self.archive_button2 = ttk.Button(
            self.image_frame,
            text="Archive Image (▶)",
            command=lambda: self.set_archive_choice(self.current_image_path2)
        )
        self.archive_button2.grid(row=2, column=2, pady=5)
        self.archive_button2.grid_remove()
        self.root.bind(
            '<Right>',
            lambda event: self.set_archive_choice(self.current_image_path2)
        )

        # Row 3: Metadata buttons
        self.metadata_button1 = ttk.Button(
            self.image_frame,
            text="Show Metadata",
            command=lambda: self.show_metadata(self.current_image_path1)
        )
        self.metadata_button1.grid(row=3, column=0, pady=5)
        self.metadata_button1.grid_remove()

        self.metadata_button2 = ttk.Button(
            self.image_frame,
            text="Show Metadata",
            command=lambda: self.show_metadata(self.current_image_path2)
        )
        self.metadata_button2.grid(row=3, column=2, pady=5)
        self.metadata_button2.grid_remove()

        # Row 4: Button Open Images
        self.open_button = ttk.Button(
            self.image_frame,
            text="Open Images",
            command=self.open_images
        )
        self.open_button.grid(row=4, column=0, columnspan=3, padx=0, pady=5)
        self.open_button.grid_remove()

        # Restore last folder if available
        if self.preferences and self.preferences.last_folder and os.path.exists(self.preferences.last_folder):
            self.folder_path_label.config(
                text=f"Folder selected: {self.preferences.last_folder}"
            )
            self.start_button.config(state='normal')
            self.rename_button.config(state='normal')

    def select_folder(self):
        """
        Opens a dialog to select the folder containing images.
        Starts from last used folder if available.
        """
        try:
            # Start from last folder if available
            initial_dir = self.app.image_folder if self.app.image_folder else None

            self.app.image_folder = filedialog.askdirectory(initialdir=initial_dir)
            if self.app.image_folder:
                self.folder_path_label.config(
                    text=f"Folder selected: {self.app.image_folder}"
                )
                self.start_button.config(state='normal')
                self.rename_button.config(state='normal')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to select folder: {e}")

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
            print(f"Error opening images: {e}")
            messagebox.showerror("Error", f"Failed to open images: {e}")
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

        self.info_label.config(text=f"Similarity Score: {similarity_score:.2f}%")

        # Display buttons
        self.archive_button1.grid()
        self.archive_button2.grid()
        self.skip_button.grid()
        self.metadata_button1.grid()
        self.metadata_button2.grid()
        self.open_button.grid()

        self.choice_var = BooleanVar()
        self.root.wait_variable(self.choice_var)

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

    def show_metadata(self, image_path):
        """
        Display metadata information for an image.

        Args:
            image_path (str): Path to the image file
        """
        try:
            if not image_path or not os.path.exists(image_path):
                messagebox.showerror(
                    "Error",
                    "Image file not found or not selected."
                )
                return

            # Create and show metadata viewer
            viewer = MetadataViewer(self.root, image_path)
            viewer.show()

        except Exception as e:
            messagebox.showerror(
                "Metadata Error",
                f"Failed to display metadata:\n{e}"
            )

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
            messagebox.showerror("Error", f"Unable to open help: {e}")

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
            messagebox.showerror("Error", "README.md file not found.")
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
