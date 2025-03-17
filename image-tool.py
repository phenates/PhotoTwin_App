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
import os
import shutil
import argparse
from tkinter import Tk, Label, Button, filedialog, messagebox, simpledialog
from PIL import Image, ImageTk

# Configuration des variables
threshold = 10  # Seuil de similarité pour la distance de Hamming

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
                        show_images(image_path, os.path.join(image_folder, existing_filename))

                        choice = display_choice_dialog(filename, existing_filename)
                        if choice == '0':
                            print("Operation canceled. No files will be moved.")
                            break
                        elif choice == '1':
                            file_to_move = image_path
                        elif choice == '2':
                            file_to_move = os.path.join(image_folder, existing_filename)
                        else:
                            print("Invalid choice. Skipping these files.")
                            continue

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

def show_images(image_path1, image_path2):
    """Display two images side by side."""
    root = Tk()
    root.title("Compare Images")

    img1 = Image.open(image_path1)
    img2 = Image.open(image_path2)

    img1 = img1.resize((300, 300), Image.ANTIALIAS)
    img2 = img2.resize((300, 300), Image.ANTIALIAS)

    img1_tk = ImageTk.PhotoImage(img1)
    img2_tk = ImageTk.PhotoImage(img2)

    label1 = Label(root, image=img1_tk)
    label2 = Label(root, image=img2_tk)

    label1.grid(row=0, column=0)
    label2.grid(row=0, column=1)

    root.mainloop()

def display_choice_dialog(filename1, filename2):
    """Display a dialog to choose which file to move."""
    choice = simpledialog.askstring("Input", f"Which file do you want to move to the backup folder?\n0: Cancel\n1: {filename1}\n2: {filename2}\nEnter 0, 1, or 2: ")
    return choice

def select_folder():
    """Select the image folder using a dialog."""
    root = Tk()
    root.withdraw()  # Hide the root window
    folder_selected = filedialog.askdirectory()
    return folder_selected

def main():
    image_folder = select_folder()
    if image_folder:
        find_and_delete_duplicates(image_folder)

if __name__ == "__main__":
    main()
