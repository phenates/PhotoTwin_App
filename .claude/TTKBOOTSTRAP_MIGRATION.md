# 🎨 Guide de Migration vers ttkbootstrap

## Vue d'ensemble

Ce guide détaille la migration progressive de PhotoTwin vers ttkbootstrap pour une UI moderne et professionnelle.

**Avantages :**
- ✅ Migration facile et progressive
- ✅ Compatible avec le code actuel
- ✅ Thèmes Bootstrap modernes (12 thèmes)
- ✅ Dark mode natif
- ✅ Widgets avancés (Meter, Floodgauge, DatePicker)
- ✅ Aucun impact sur les performances

---

## Phase 1: Installation (15 min)

### 1.1 Ajouter la dépendance

```bash
pip install ttkbootstrap
```

Ajouter à `requirements.txt`:
```txt
ttkbootstrap>=1.10.1
```

### 1.2 Test d'import

```python
# Test rapide
python -c "import ttkbootstrap; print(f'ttkbootstrap {ttkbootstrap.__version__} installed')"
```

---

## Phase 2: Migration du thème principal (30 min)

### 2.1 Modifier `src/main.py`

**AVANT :**
```python
from ttkthemes import ThemedTk

def main():
    root = ThemedTk(theme="radiance")
    app = PhotoTwinApp(root)
    root.mainloop()
```

**APRÈS :**
```python
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

def main():
    # Créer fenêtre avec thème moderne
    root = ttk.Window(
        title=f"{APP_NAME} {VERSION}",
        themename="flatly",  # ou "darkly" pour dark mode
        size=(1200, 800),
        resizable=(True, True),
        position=(100, 100)  # Position initiale
    )

    app = PhotoTwinApp(root)
    root.mainloop()
```

### 2.2 Thèmes disponibles

```python
# Light themes
"flatly"      # ✅ Recommandé - Clean et moderne
"cosmo"       # Minimaliste
"litera"      # Élégant
"journal"     # Professionnel
"minty"       # Vert menthe
"pulse"       # Violet
"sandstone"   # Beige
"united"      # Orange
"yeti"        # Bleu clair

# Dark themes
"darkly"      # ✅ Recommandé - Dark élégant
"superhero"   # Dark avec bleu
"cyborg"      # Dark avec cyan
```

### 2.3 Tester le changement

```bash
python -m src.main
```

---

## Phase 3: Moderniser les widgets (1-2 heures)

### 3.1 Modifier les imports dans `src/ui/main_window.py`

**AVANT :**
```python
from tkinter import ttk
```

**APRÈS :**
```python
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.tooltip import ToolTip
```

### 3.2 Boutons avec bootstyle

**Style disponibles :**
- `primary` - Bleu (action principale)
- `secondary` - Gris (action secondaire)
- `success` - Vert (confirmation, démarrage)
- `info` - Cyan (information)
- `warning` - Orange (attention)
- `danger` - Rouge (suppression, archive)
- `light` - Clair
- `dark` - Sombre

**Variants :**
- Défaut: Bouton plein
- `-outline` : Bordure seulement
- `-link` : Style lien

**Exemples :**

```python
# Bouton Start (vert, action positive)
self.start_button = ttk.Button(
    self.top_area2,
    text="▶ Start Comparison",
    bootstyle="success",  # ou "success-outline"
    command=self.app.start_finding_process
)

# Bouton Stop (rouge, action d'arrêt)
self.stop_button = ttk.Button(
    self.top_area2,
    text="⏹ Stop",
    bootstyle="danger-outline",
    command=self.app.stop_finding_process,
    state='disabled'
)

# Bouton Archive (orange, attention)
self.archive_button1 = ttk.Button(
    self.image_frame,
    text="🗂️ Archive Left",
    bootstyle="warning",
    command=lambda: self.set_archive_choice(self.current_image_path1)
)

# Bouton Skip (gris, secondaire)
self.skip_button = ttk.Button(
    self.image_frame,
    text="⏭️ Skip",
    bootstyle="secondary",
    command=self.skip_operation
)

# Bouton Metadata (cyan, info)
self.metadata_button1 = ttk.Button(
    self.image_frame,
    text="ℹ️ Show Metadata",
    bootstyle="info-outline",
    command=lambda: self.show_metadata(self.current_image_path1)
)
```

### 3.3 Progress bar moderne

**AVANT :**
```python
self.progress_bar = ttk.Progressbar(
    self.status_frame,
    mode='determinate'
)
```

**APRÈS :**
```python
# Progress bar avec animation striée
self.progress_bar = ttk.Progressbar(
    self.status_frame,
    bootstyle="success-striped",  # ou "info-striped", "warning-striped"
    mode='determinate',
    length=400
)

# Pour mode indéterminé (recherche en cours)
self.progress_bar = ttk.Progressbar(
    self.status_frame,
    bootstyle="info-striped",
    mode='indeterminate'
)
```

### 3.4 Tooltips modernes

```python
from ttkbootstrap.tooltip import ToolTip

# Ajouter tooltip sur threshold entry
ToolTip(
    self.threshold_entry,
    text="Similarity threshold (0-100%)\nHigher = stricter matching",
    bootstyle="info"
)

# Tooltip sur hash size
ToolTip(
    self.hash_size_entry,
    text="Hash size for comparison\nHigher = more accurate but slower",
    bootstyle="info"
)

# Tooltip avec delay
ToolTip(
    self.start_button,
    text="Start comparing images in selected folder",
    bootstyle="success",
    delay=500  # ms
)
```

---

## Phase 4: Améliorer la comparaison d'images (1 heure)

### 4.1 Cartes pour les images

**AVANT :**
```python
# Images dans frame simple
self.image_label1 = ttk.Label(self.image_frame)
self.image_label2 = ttk.Label(self.image_frame)
```

**APRÈS :**
```python
# Créer des cartes (LabelFrame) pour chaque image
self.image_card1 = ttk.LabelFrame(
    self.image_frame,
    text="📷 Image 1",
    bootstyle="primary",
    padding=10
)
self.image_card1.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')

self.image_card2 = ttk.LabelFrame(
    self.image_frame,
    text="📷 Image 2",
    bootstyle="primary",
    padding=10
)
self.image_card2.grid(row=0, column=2, padx=10, pady=10, sticky='nsew')

# Images dans les cartes
self.image_label1 = ttk.Label(self.image_card1)
self.image_label1.pack(pady=5)

self.image_label2 = ttk.Label(self.image_card2)
self.image_label2.pack(pady=5)
```

### 4.2 Badge de similarité stylé

```python
def update_similarity_badge(self, similarity_score):
    """Update similarity badge with dynamic color"""
    # Choisir la couleur selon le score
    if similarity_score >= 95:
        style = "success"  # Vert (très similaire)
    elif similarity_score >= 85:
        style = "info"     # Bleu (similaire)
    elif similarity_score >= 70:
        style = "warning"  # Orange (moyennement similaire)
    else:
        style = "danger"   # Rouge (peu similaire)

    # Créer badge
    similarity_badge = ttk.Label(
        self.info_frame,
        text=f"{similarity_score:.1f}%",
        bootstyle=f"{style}-inverse",  # Inverse = texte blanc sur fond coloré
        font=("Helvetica", 24, "bold"),
        padding=10
    )
    similarity_badge.pack(pady=10)
```

### 4.3 Meter widget pour le score

```python
from ttkbootstrap.widgets import Meter

# Créer meter pour visualiser la similarité
self.similarity_meter = Meter(
    self.info_frame,
    metersize=200,
    amountused=0,
    amounttotal=100,
    metertype="semi",  # ou "full" pour cercle complet
    subtext="Similarity Score",
    interactive=False,
    bootstyle="success",
    textright="%",
    stripethickness=10
)
self.similarity_meter.pack(pady=20)

# Mise à jour dynamique
def show_images(self, image_path1, image_path2, similarity_score):
    # ... affichage images ...

    # Mettre à jour meter avec animation
    self.similarity_meter.configure(amountused=similarity_score)

    # Changer couleur selon score
    if similarity_score >= 90:
        self.similarity_meter.configure(bootstyle="success")
    elif similarity_score >= 75:
        self.similarity_meter.configure(bootstyle="info")
    else:
        self.similarity_meter.configure(bootstyle="warning")
```

---

## Phase 5: Dark Mode Toggle (30 min)

### 5.1 Ajouter préférence de thème

Dans `src/config/user_preferences.py`:

```python
@dataclass
class UserPreferences:
    threshold: float = 95.0
    hash_size: int = 8
    last_folder: str = ""
    window_geometry: str = ""
    theme: str = "flatly"  # Déjà existant
    dark_mode: bool = False  # ✅ Ajouter cette ligne
```

### 5.2 Créer toggle dans `src/ui/main_window.py`

```python
def setup_theme_toggle(self):
    """Add theme toggle button/menu"""
    # Bouton pour toggle dark mode
    self.theme_button = ttk.Checkbutton(
        self.top_frame,
        text="🌙 Dark Mode",
        bootstyle="round-toggle",
        command=self.toggle_theme
    )
    self.theme_button.pack(side='right', padx=10)

    # Restaurer état du dark mode
    if self.preferences and self.preferences.dark_mode:
        self.theme_button.invoke()

def toggle_theme(self):
    """Toggle between light and dark theme"""
    current_theme = self.root.style.theme.name

    if "dark" in current_theme.lower():
        # Switch to light
        new_theme = "flatly"
        self.preferences.dark_mode = False
    else:
        # Switch to dark
        new_theme = "darkly"
        self.preferences.dark_mode = True

    # Apply new theme
    self.root.style.theme_use(new_theme)

    # Save preference
    self.preferences.theme = new_theme
    self.preferences.save()

    logger.info(f"Theme changed to: {new_theme}")
```

### 5.3 Restaurer thème au démarrage

Dans `src/main.py`:

```python
def main():
    # Charger préférences
    preferences = UserPreferences.load()

    # Utiliser le thème sauvegardé
    theme = preferences.theme if preferences.theme else "flatly"

    root = ttk.Window(
        title=f"{APP_NAME} {VERSION}",
        themename=theme,  # ✅ Utiliser le thème sauvegardé
        size=(1200, 800)
    )

    app = PhotoTwinApp(root)
    root.mainloop()
```

---

## Phase 6: Widgets avancés (1 heure)

### 6.1 Floodgauge pour progression globale

```python
from ttkbootstrap.widgets import Floodgauge

# Créer floodgauge pour progression animée
self.overall_progress = Floodgauge(
    self.status_frame,
    bootstyle="success",
    font=("Helvetica", 20, "bold"),
    mask="Processing: {}%",
    maximum=100,
    value=0
)
self.overall_progress.pack(fill='x', pady=10)

# Mise à jour
def update_progress(self, current, total):
    percent = (current / total) * 100
    self.overall_progress.configure(value=percent)
```

### 6.2 Dialogs modernes

```python
from ttkbootstrap.dialogs import Messagebox

# Remplacer messagebox standard par ttkbootstrap

# Success
Messagebox.ok(
    title="Success",
    message="All images processed successfully!",
    alert=True
)

# Error
Messagebox.show_error(
    title="Error",
    message="Failed to open image file",
    parent=self.root
)

# Warning avec choix
result = Messagebox.yesno(
    title="Confirm Archive",
    message="Archive this image permanently?",
    alert=True
)
if result == "Yes":
    self.archive_image()

# Info
Messagebox.show_info(
    title="Information",
    message=f"Found {count} duplicate images",
    parent=self.root
)
```

### 6.3 DatePicker (pour futurs filtres)

```python
from ttkbootstrap.dialogs import Querybox

# Date picker dialog
date = Querybox.get_date(
    parent=self.root,
    title="Select Start Date",
    firstweekday=0,  # Monday
    startdate=None,
    bootstyle="primary"
)

if date:
    print(f"Selected: {date.strftime('%Y-%m-%d')}")
```

---

## Phase 7: Responsive Design (1 heure)

### 7.1 Grid weights

```python
def setup_main_window(self):
    # Configurer poids pour redimensionnement
    self.root.columnconfigure(0, weight=1)
    self.root.rowconfigure(0, weight=1)

    # Frame principal
    self.main_frame.columnconfigure(0, weight=1)
    self.main_frame.rowconfigure(1, weight=1)  # image_frame prend l'espace

    # Image frame
    self.image_frame.columnconfigure(0, weight=1)
    self.image_frame.columnconfigure(2, weight=1)
    self.image_frame.rowconfigure(0, weight=1)
```

### 7.2 Bind resize event

```python
def setup_main_window(self):
    # ... création widgets ...

    # Bind resize
    self.root.bind('<Configure>', self.on_window_resize)

def on_window_resize(self, event):
    """Handle window resize"""
    if event.widget == self.root:
        width = event.width
        height = event.height

        # Recalculer tailles d'images
        if hasattr(self, 'current_image_path1') and self.current_image_path1:
            self.update_image_display()

        # Adapter fonts si écran petit
        if width < 800:
            font_size = 9
        else:
            font_size = 10

        # Appliquer aux labels
        self.status_label.configure(font=("Helvetica", font_size))

def update_image_display(self):
    """Recalculate and display images at correct size"""
    if not (self.current_image_path1 and self.current_image_path2):
        return

    # Calculer taille disponible
    frame_width = self.image_frame.winfo_width() // 2 - 40
    frame_height = self.image_frame.winfo_height() - 200

    # Recharger et redimensionner
    img1 = Image.open(self.current_image_path1)
    img2 = Image.open(self.current_image_path2)

    img1.thumbnail((frame_width, frame_height), Image.LANCZOS)
    img2.thumbnail((frame_width, frame_height), Image.LANCZOS)

    self.img1_tk = ImageTk.PhotoImage(img1)
    self.img2_tk = ImageTk.PhotoImage(img2)

    self.image_label1.config(image=self.img1_tk)
    self.image_label2.config(image=self.img2_tk)
```

---

## Phase 8: Tests (30 min)

### 8.1 Checklist de validation

- [ ] Application démarre sans erreur
- [ ] Thème appliqué correctement
- [ ] Tous les boutons fonctionnent
- [ ] Progress bar s'anime correctement
- [ ] Tooltips s'affichent
- [ ] Dark mode toggle fonctionne
- [ ] Thème sauvegardé et restauré
- [ ] Comparaison d'images fonctionne
- [ ] Metadata viewer fonctionne
- [ ] Resize window fonctionne
- [ ] Tests sur différentes résolutions (1920x1080, 1366x768, 1280x720)

### 8.2 Test rapide

```bash
# Lancer l'app
python -m src.main

# Vérifier:
# 1. Thème moderne appliqué
# 2. Toggle dark mode
# 3. Comparer des images
# 4. Redimensionner fenêtre
# 5. Afficher métadonnées
```

---

## Exemples de code complet

### Exemple: Bouton modernisé

**AVANT:**
```python
self.start_button = ttk.Button(
    self.top_area2,
    text="Start",
    command=self.app.start_finding_process
)
self.start_button.pack(pady=5)
```

**APRÈS:**
```python
import ttkbootstrap as ttk
from ttkbootstrap.tooltip import ToolTip

self.start_button = ttk.Button(
    self.top_area2,
    text="▶ Start Comparison",
    bootstyle="success",
    command=self.app.start_finding_process,
    width=20
)
self.start_button.pack(pady=5)

# Ajouter tooltip
ToolTip(
    self.start_button,
    text="Start comparing images\nKeyboard: Ctrl+S",
    bootstyle="success"
)
```

### Exemple: Frame modernisé

**AVANT:**
```python
self.top_area1 = ttk.LabelFrame(
    self.top_frame,
    text=" Folder: "
)
```

**APRÈS:**
```python
self.top_area1 = ttk.LabelFrame(
    self.top_frame,
    text="📁 Folder Selection",
    bootstyle="primary",
    padding=10
)
```

---

## Ressources

- **Documentation:** https://ttkbootstrap.readthedocs.io/
- **GitHub:** https://github.com/israel-dryer/ttkbootstrap
- **Gallery:** https://ttkbootstrap.readthedocs.io/en/latest/gallery/
- **Themes:** https://ttkbootstrap.readthedocs.io/en/latest/themes/

---

## Notes importantes

1. **Compatibilité**: ttkbootstrap est 100% compatible avec tkinter/ttk
2. **Migration progressive**: Vous pouvez migrer widget par widget
3. **Performance**: Aucun impact négatif sur les performances
4. **Taille**: Dépendance légère (~2MB)
5. **Python**: Requiert Python 3.7+

---

**Dernière mise à jour:** 15 Janvier 2025
