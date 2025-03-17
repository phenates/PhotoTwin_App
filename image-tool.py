import os
import sys
import shutil
import cv2
import numpy as np
from tkinter import Tk, Label, Button, Toplevel, filedialog, messagebox, ttk
from PIL import Image, ImageTk

class ImageDuplicateFinder:
    def __init__(self, threshold=15):
        self.threshold = threshold
        self.required_libraries = {
            "cv2": "opencv-python",
            "numpy": "numpy",
            "PIL": "Pillow"
        }

    def check_libraries(self):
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
            print(f"Les bibliothèques suivantes sont manquantes : {', '.join(missing_libraries)}")
            print("Pour les installer, exécutez la commande suivante :")
            print(f"pip install {' '.join(missing_libraries)}")
            sys.exit(1)

    @staticmethod
    def calculate_image_hash(image_path):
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
        try:
            return np.count_nonzero(hash1 != hash2)
        except Exception as e:
            print(f"Error calculating Hamming distance: {e}")
            return float('inf')

    def show_images(self, image_path1, image_path2, distance):
        top_level = Toplevel()
        top_level.title("Compare Images")

        try:
            img1 = Image.open(image_path1)
            img2 = Image.open(image_path2)
        except Exception as e:
            print(f"Error opening images: {e}")
            return None

        img1 = img1.resize((300, 300), Image.LANCZOS)
        img2 = img2.resize((300, 300), Image.LANCZOS)

        img1_tk = ImageTk.PhotoImage(img1)
        img2_tk = ImageTk.PhotoImage(img2)

        label1 = Label(top_level, image=img1_tk)
        label2 = Label(top_level, image=img2_tk)

        label1.image = img1_tk
        label2.image = img2_tk

        label1.grid(row=0, column=0)
        label2.grid(row=0, column=1)

        info_label = Label(top_level, text=f"Hamming Distance: {distance}")
        info_label.grid(row=2, column=0, columnspan=2, pady=10)

        choice = None

        def set_choice(selected_image_path):
            nonlocal choice
            choice = selected_image_path
            top_level.destroy()

        button1 = Button(top_level, text="Move This Image", command=lambda: set_choice(image_path1))
        button2 = Button(top_level, text="Move This Image", command=lambda: set_choice(image_path2))
        exit_button = Button(top_level, text="Cancel", command=top_level.destroy)

        button1.grid(row=3, column=0, pady=10)
        button2.grid(row=3, column=1, pady=10)
        exit_button.grid(row=4, column=0, columnspan=2, pady=10)

        top_level.wait_window()

        return choice

    def find_and_move_duplicates(self, image_folder):
        backup_folder = os.path.join(image_folder, 'backup')
        os.makedirs(backup_folder, exist_ok=True)

        image_hashes = {}
        total_images = len([f for f in os.listdir(image_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
        progress = 0

        progress_window = Toplevel()
        progress_window.title("Progress")
        progress_label = Label(progress_window, text="Processing images...")
        progress_label.pack()
        progress_bar = ttk.Progressbar(progress_window, maximum=total_images, length=300)
        progress_bar.pack()

        try:
            for filename in os.listdir(image_folder):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    image_path = os.path.join(image_folder, filename)
                    image_hash = self.calculate_image_hash(image_path)

                    if image_hash is None:
                        continue

                    duplicate = False
                    for existing_filename, existing_hash in image_hashes.items():
                        distance = self.hamming_distance(image_hash, existing_hash)
                        print(f"Comparing {filename} with {existing_filename}: Hamming Distance = {distance}")
                        if distance <= self.threshold:
                            choice = self.show_images(image_path, os.path.join(image_folder, existing_filename), distance)

                            if choice is None:
                                print("Operation canceled. No files will be moved.")
                                break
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
                        image_hashes[filename] = image_hash

                progress += 1
                progress_bar['value'] = progress
                progress_window.update_idletasks()

        except Exception as e:
            print(f"Error processing images in folder: {e}")

        progress_window.destroy()

    @staticmethod
    def select_folder():
        root = Tk()
        root.withdraw()
        script_directory = os.path.dirname(os.path.abspath(__file__))
        folder_selected = filedialog.askdirectory(initialdir=script_directory)
        return folder_selected

def main():
    finder = ImageDuplicateFinder()
    finder.check_libraries()
    image_folder = finder.select_folder()
    if image_folder:
        finder.find_and_move_duplicates(image_folder)

if __name__ == "__main__":
    main()
