Architecture Proposée
Structure des fichiers
src/ui/
├── app_window_manager.py          # Orchestrateur principal (UIController)
├── components/
│   ├── __init__.py
│   ├── top_button_bar.py          # TopButtonBarManager
│   ├── frame_manager.py           # FrameManager (gestion show/hide)
│   └── log_manager.py             # LogManager (widget collapsable)
├── frames/
│   ├── __init__.py
│   ├── welcome_frame.py           # WelcomeFrame (dashboard + help)
│   ├── similarity_frame.py        # SimilarityFrame (existant refactoré)
│   ├── rename_frame.py            # RenameFrame (existant refactoré)
│   └── settings_frame.py          # SettingsFrame (nouveau)
└── similarity/                     # Existant, à conserver
    └── similarity_review_manager.py

Responsabilités des composants
1. app_window_manager.py (UIController)
class AppWindowManager:
    """
    Orchestrateur principal de l'interface utilisateur.
    Responsabilités:
    - Création et configuration de la fenêtre principale
    - Coordination entre TopButtonBar, FrameManager, LogManager
    - Gestion des événements de navigation
    - Interface avec le contrôleur métier (PhotoTwinController)
    """
    - __init__(root, controller)
    - setup_window()
    - setup_ui_components()
    - on_navigation_change(frame_name)
    - show_frame(frame_name)
    - get_current_frame()
2. components/top_button_bar.py (TopButtonBarManager)
class TopButtonBarManager:
    """
    Gestion de la barre de navigation supérieure.
    Responsabilités:
    - Création des boutons (icône + texte)
    - Gestion de l'état actif/inactif
    - Callback vers AppWindowManager lors des clics
    """
    - __init__(parent, on_button_click_callback)
    - create_buttons()
    - create_button(name, icon, text)
    - set_active_button(button_name)
    - highlight_button(button)
    - unhighlight_all()
3. components/frame_manager.py (FrameManager)
class FrameManager:
    """
    Gestion du cycle de vie et de l'affichage des frames.
    Responsabilités:
    - Création et stockage des frames (pattern Factory)
    - Show/hide des frames (pas de destroy/recréation)
    - Gestion de la pile de navigation (optionnel)
    """
    - __init__(parent, controller)
    - register_frame(name, frame_class)
    - create_all_frames()
    - show_frame(frame_name)
    - hide_all_frames()
    - get_frame(frame_name)
    - get_current_frame_name()
4. components/log_manager.py (LogManager)
class LogManager:
    """
    Gestion du widget de logs collapsable.
    Responsabilités:
    - Création du widget de logs avec bouton collapse
    - Gestion de l'état visible/masqué
    - Interface pour ajouter des logs
    - Optionnel: filtres, niveaux de log
    """
    - __init__(parent)
    - create_log_widget()
    - toggle_visibility()
    - add_log(message, level)
    - clear_logs()
    - is_visible()
5. frames/welcome_frame.py (WelcomeFrame)
class WelcomeFrame(ctk.CTkFrame):
    """
    Frame d'accueil avec dashboard et aide.
    Responsabilités:
    - Affichage du dashboard (stats, projets récents)
    - Section d'aide/description des fonctionnalités
    - Liens rapides vers les autres frames
    """
    - __init__(parent, controller)
    - setup_dashboard_section()
    - setup_help_section()
    - create_quick_actions()
    - update_stats()  # Appelé lors du show
6. frames/similarity_frame.py (SimilarityFrame)
class SimilarityFrame(ctk.CTkFrame):
    """
    Frame pour la détection de similarité (refactoré).
    Responsabilités:
    - UI de sélection de dossier
    - Paramètres de détection
    - Déclenchement de l'analyse
    - Affichage des résultats (délégué à SimilarityReviewManager)
    """
    - __init__(parent, controller)
    - setup_controls()
    - setup_results_area()
    - on_analyze_click()
    - display_results(results)
7. frames/rename_frame.py (RenameFrame)
class RenameFrame(ctk.CTkFrame):
    """
    Frame pour le renommage de fichiers (refactoré).
    Responsabilités:
    - UI de sélection de dossier
    - Configuration des patterns de renommage
    - Prévisualisation et exécution
    """
    - __init__(parent, controller)
    - setup_controls()
    - setup_preview_area()
    - on_rename_click()
8. frames/settings_frame.py (SettingsFrame)
class SettingsFrame(ctk.CTkFrame):
    """
    Frame de configuration de l'application.
    Responsabilités:
    - Paramètres d'apparence (thème, taille de police)
    - Chemins par défaut
    - Sauvegarde/chargement des préférences
    """
    - __init__(parent, controller)
    - setup_appearance_section()
    - setup_paths_section()
    - on_theme_change()
    - on_save_settings()
    - load_settings()
🎯 Flux de navigation
User Click "Similarity" Button
        ↓
TopButtonBarManager.on_button_click()
        ↓
AppWindowManager.on_navigation_change("similarity")
        ↓
AppWindowManager.show_frame("similarity")
        ↓
FrameManager.show_frame("similarity")
        ↓
FrameManager.hide_all_frames() + similarity_frame.pack()
        ↓
TopButtonBarManager.set_active_button("similarity")
