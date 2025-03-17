import os
import sys
import subprocess

# Liste des bibliothèques nécessaires
required_libraries = {
    "cv2": "opencv-python",
    "numpy": "numpy",
    "PIL": "Pillow"
}

def check_libraries():
    """Vérifie si les bibliothèques nécessaires sont installées et propose de les installer si elles sont manquantes."""
    missing_libraries = []
    for library, package in required_libraries.items():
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

# Vérification des bibliothèques
check_libraries()

import cv2
import numpy as np
import shutil
import argparse
from tkinter import Tk, Label, Button, filedialog, messagebox, simpledialog, Toplevel
from PIL import Image, ImageTk

# Configuration des variables
threshold = 15  # Seuil de similarité pour la distance de Hamming

def calculate_image_hash(image_path):
    """Calculate the perceptual hash of an image."""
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

def hamming_distance(hash1, hash2):
    """Calculate the Hamming distance between two hashes."""
    try:
        return np.count_nonzero(hash1 != hash2)
    except Exception as e:
        print(f"Error calculating Hamming distance: {e}")
        return float('inf')  # Return a high value to indicate an error

def show_images(image_path1, image_path2):
    """Display two images side by side with buttons to choose which image to move."""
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

    label1.image = img1_tk  # Keep a reference!
    label2.image = img2_tk  # Keep a reference!

    label1.grid(row=0, column=0)
    label2.grid(row=0, column=1)

    # Variable to store the choice
    choice = None

    def set_choice(selected_image_path):
        nonlocal choice
        choice = selected_image_path
        top_level.destroy()

    # Add buttons to choose which image to move
    button1 = Button(top_level, text="Move This Image", command=lambda: set_choice(image_path1))
    button2 = Button(top_level, text="Move This Image", command=lambda: set_choice(image_path2))
    exit_button = Button(top_level, text="Cancel", command=top_level.destroy)

    button1.grid(row=1, column=0, pady=10)
    button2.grid(row=1, column=1, pady=10)
    exit_button.grid(row=2, column=0, columnspan=2, pady=10)

    # Wait for the window to be closed
    top_level.wait_window()

    return choice

def find_and_delete_duplicates(image_folder):
    """Find and move duplicate images to a backup folder."""
    backup_folder = os.path.join(image_folder, 'backup')  # Dossier de sauvegarde pour les duplicatas
    os.makedirs(backup_folder, exist_ok=True)

    image_hashes = {}

    try:
        for filename in os.listdir(image_folder):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_path = os.path.join(image_folder, filename)
                image_hash = calculate_image_hash(image_path)

                if image_hash is None:
                    continue  # Skip this image if there was an error processing it

                duplicate = False
                for existing_filename, existing_hash in image_hashes.items():
                    distance = hamming_distance(image_hash, existing_hash)
                    print(f"Comparing {filename} with {existing_filename}: Hamming Distance = {distance}")
                    if distance <= threshold:
                        choice = show_images(image_path, os.path.join(image_folder, existing_filename))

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
    except Exception as e:
        print(f"Error processing images in folder: {e}")


def display_choice_dialog(filename1, filename2):
    """Display a dialog to choose which file to move."""
    choice = simpledialog.askstring("Input", f"Which file do you want to move to the backup folder?\n0: Cancel\n1: {filename1}\n2: {filename2}\nEnter 0, 1, or 2: ")
    return choice

def select_folder():
    """Select the image folder using a dialog with the script's directory as the default."""
    root = Tk()
    root.withdraw()  # Hide the root window
    script_directory = os.path.dirname(os.path.abspath(__file__))
    folder_selected = filedialog.askdirectory(initialdir=script_directory)
    return folder_selected

def main():
    image_folder = select_folder()
    if image_folder:
        find_and_delete_duplicates(image_folder)

if __name__ == "__main__":
    main()
