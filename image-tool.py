import cv2
import numpy as np
import os
import shutil
import argparse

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
                        confirmation = input(f"The images {filename} and {existing_filename} are similar. Do you want to open them? (yes/no/y/n): ")
                        if confirmation.lower() in ['yes', 'y']:
                            try:
                                os.startfile(image_path)  # Ouvre l'image actuelle
                                os.startfile(os.path.join(image_folder, existing_filename))  # Ouvre l'image existante
                            except Exception as e:
                                print(f"Error opening files: {e}")
                                continue

                        choice = input(f"Which file do you want to move to the backup folder?\n0: Cancel\n1: {filename}\n2: {existing_filename}\nEnter 0, 1, or 2: ")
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

                        move_confirmation = input(f"Do you want to move the selected image to the backup folder? (yes/no/y/n): ")
                        if move_confirmation.lower() in ['yes', 'y']:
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

def main():
    parser = argparse.ArgumentParser(description="Find and move duplicate images.")
    parser.add_argument("image_folder", type=str, help="Path to the folder containing images.")
    args = parser.parse_args()

    find_and_delete_duplicates(args.image_folder)

if __name__ == "__main__":
    main()
