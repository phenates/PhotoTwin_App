#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SimilarImageFinderApp v 0.2

Description:
Ce script est une application PyQt5 qui permet de trouver des images similaires dans un dossier donné.
Il utilise des hachages d'images pour comparer les images et déplace les doublons dans un dossier de sauvegarde.

Fonctionnalités:
- Sélection d'un dossier d'images via une interface graphique.
- Calcul des hachages d'images pour comparaison.
- Affichage des images similaires et demande à l'utilisateur de choisir celle à déplacer.
- Déplacement des images doublons dans un dossier de sauvegarde.

Dépendances:
- OpenCV (cv2)
- NumPy
- Pillow

@author: phenates
Licence : [Type de licence, si applicable]
"""

import os
import sys
import shutil
import cv2
import numpy as np
from tkinter import Tk, Label, Button, Frame, filedialog, messagebox, ttk, BooleanVar, Text, END, font, Entry
from PIL import Image, ImageTk

class SimilarImageFinderApp:
    def __init__(self, root):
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
        self.set_fullscreen()  # Appel de la méthode pour configurer le plein écran

    def set_fullscreen(self):
        # self.root.attributes('-fullscreen', True)
        self.root.state('zoomed')
        self.root.bind("<Escape>", self.exit_fullscreen)

    def exit_fullscreen(self, event=None):
        self.root.attributes('-fullscreen', False)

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
            messagebox.showerror("Missing Libraries", f"Les bibliothèques suivantes sont manquantes : {', '.join(missing_libraries)}\nPour les installer, exécutez la commande suivante :\npip install {' '.join(missing_libraries)}")
            sys.exit(1)

    def setup_ui(self):
        # Frame principal pour contenir tous les widgets
        self.main_frame = Frame(self.root)
        self.main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        # Frame pour contenir les deux zones côte à côte en haut
        self.top_frame = Frame(self.main_frame, bd=1, relief="solid")
        self.top_frame.pack(side='top', fill='x', pady=5)

        # Zone de gauche pour les boutons et la barre de progression
        self.left_frame = Frame(self.top_frame, bd=1, relief="solid")
        self.left_frame.pack(side='left', padx=5, pady=5, fill='both', expand=True)

        self.select_button = Button(self.left_frame, text="Select Image Folder", command=self.select_folder)
        self.select_button.pack(pady=5)

        self.start_button = Button(self.left_frame, text="Start Finding Duplicates", command=self.start_finding_duplicates, state='disabled')
        self.start_button.pack(pady=5)

        self.status_label = Label(self.left_frame, text="Status: Idle")
        self.status_label.pack(pady=5)

        self.progress_bar = ttk.Progressbar(self.left_frame, maximum=100, length=300)
        self.progress_bar.pack(pady=5)

        # Ajout du champ de saisie pour le seuil
        self.threshold_label = Label(self.left_frame, text="Threshold:")
        self.threshold_label.pack(pady=5)

        self.threshold_entry = Entry(self.left_frame)
        self.threshold_entry.insert(0, str(self.threshold))
        self.threshold_entry.pack(pady=5)

        # Zone de droite pour la description
        self.right_frame = Frame(self.top_frame, bd=1, relief="solid")
        self.right_frame.pack(side='right', padx=5, pady=5, fill='both', expand=True)

        self.description_text = Text(self.right_frame, height=5, width=80, state='disabled', wrap='word', bg='lightgrey', font=("Helvetica", 10))
        self.description_text.pack(fill='both', expand=True)
        self.description_text.config(state='normal')
        self.description_text.insert(END, "Bienvenue dans l'application Image Duplicate Finder!\n\n"
                                          "Cette application vous permet de trouver et de gérer les images en double dans un dossier.\n"
                                          "Sélectionnez un dossier contenant vos images, et l'application calculera les doublons en fonction d'un seuil de similarité.\n"
                                          "Vous pouvez ensuite choisir de déplacer les doublons vers un dossier de sauvegarde.")
        self.description_text.config(state='disabled')

        # Frame pour les images, centré en dessous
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

        # Frame dédiée pour les logs en bas avec une hauteur réduite
        self.log_frame = Frame(self.main_frame, bd=1, relief="solid")
        self.log_frame.pack(side='bottom', fill='x', pady=5)

        self.log_text = Text(self.log_frame, height=5, state='disabled')
        self.log_text.pack(padx=10, pady=5, fill='x')

        # Configuration des tags pour la couleur et le style
        self.log_text.tag_configure("normal", foreground="black")
        self.log_text.tag_configure("image_name", foreground="blue", font=font.Font(weight="bold"))

        # Redirection de la sortie standard vers le widget Text
        sys.stdout = self.TextRedirector(self.log_text, "stdout")
        sys.stderr = self.TextRedirector(self.log_text, "stderr")

    def select_folder(self):
        self.image_folder = filedialog.askdirectory()
        if self.image_folder:
            self.status_label.config(text=f"Folder selected: {self.image_folder}")
            self.start_button.config(state='normal')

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

        # Mettre à jour les labels avec les noms des images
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
        self.choice = selected_image_path
        self.choice_var.set(True)

    def cancel_operation(self):
        self.choice = None
        self.choice_var.set(True)

    def find_and_move_duplicates(self):
        # Mettre à jour le seuil avec la valeur saisie par l'utilisateur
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
        self.status_label.config(text="Processing images...")
        self.image_hashes = {}
        self.find_and_move_duplicates()

    class TextRedirector:
        def __init__(self, widget, tag="stdout"):
            self.widget = widget
            self.tag = tag

        def write(self, str):
            self.widget.config(state='normal')
            # Utilisation des tags pour colorer et mettre en gras le texte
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
            pass

def main():
    root = Tk()
    app = SimilarImageFinderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
