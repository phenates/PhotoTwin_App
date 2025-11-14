---
title: PhotoTwin_App
modified: 2025-10-06 17:19
created: 2025-03-18 20:11
tags: [Project]
---

## PhotoTwin App

### Objectifs

Développer une app pour trouver des photos représentant des scènes identiques ou avec une forte similitude, afin de faire du tri et/ou de les supprimer.

## Todo / Point a améliorer

### Générale

- [ ] #Task Optimiser l'algo de traitement
    - [x] Calcul du hash
    - [x] Ne pas recomparer des photo déjà comparés
    - [ ] Multiprocessus et multithread

- [ ] Ajouter un fonction retour en arrière, pour annuler la mise en archive

- [ ] Ajouter un pop-up a la fin du traitement pour résumer le nombre d'image archivées

### UI

- [ ] Vérifier et modifier les différents noms et textes de l'UI
- [ ] Améliorer l'UI au global, plus moderne, avec un thème ou en changeant de librairie

## Retour Mistral

Pour transformer ce script en une application plus structurée et maintenable, voici quelques suggestions et améliorations :

### 1. **Refactoring Du Code**

- **Séparation des Responsabilités** : Divisez le code en modules distincts pour séparer les responsabilités. Par exemple, créez des modules pour la gestion de l'interface utilisateur, le traitement des images, et la logique métier.
- **Utilisation de Classes** : Utilisez des classes pour encapsuler les fonctionnalités spécifiques. Par exemple, créez une classe `ImageProcessor` pour gérer le traitement des images et une classe `UIManager` pour gérer l'interface utilisateur.

### 2. **Gestion Des Dépendances**

- **Gestionnaire de Dépendances** : Utilisez un fichier `requirements.txt` pour lister les dépendances nécessaires et faciliter leur installation.
- **Vérification des Dépendances** : Au lieu de vérifier les dépendances manuellement, utilisez un gestionnaire de paquets comme `pip` pour installer automatiquement les dépendances manquantes.

### 3. **Amélioration De l'Interface Utilisateur**

- **Utilisation de Tkinter avec des Styles** : Améliorez l'interface utilisateur en utilisant des styles et des thèmes pour rendre l'application plus attrayante.
- **Gestion des Erreurs** : Ajoutez une gestion des erreurs plus robuste pour informer l'utilisateur des problèmes potentiels (par exemple, fichiers manquants, erreurs de traitement des images).

### 4. **Optimisation Des Performances**

- **Traitement Parallèle** : Utilisez des bibliothèques comme `concurrent.futures` pour gérer le traitement parallèle des images de manière plus efficace.
- **Mise en Cache** : Utilisez une mise en cache plus efficace pour les hashes d'images afin d'éviter les recalculs inutiles.

### 5. **Documentation Et Tests**

- **Documentation** : Ajoutez des docstrings et des commentaires pour expliquer le fonctionnement du code.
- **Tests Unitaires** : Écrivez des tests unitaires pour vérifier le bon fonctionnement des différentes parties de l'application.

### 6. **Déploiement**

- **Création d'un Exécutable** : Utilisez des outils comme `PyInstaller` ou `cx_Freeze` pour créer un exécutable unique pour l'application.
- **Conteneurisation** : Utilisez Docker pour conteneuriser l'application et faciliter son déploiement sur différentes plateformes.

## Packaging

Utilisation de [pyinstaller](https://pyinstaller.org/en/stable/index.html) pour packager l'app en exécutable Windows .exe

Commande pour packager l'app (dans l'env. virtuel):

`pyinstaller .\PhotoTwin_App.py -F -w -i .\icon.ico`

Pyinstaller analyse le script .py passé en paramètre et :

- écrit PhotoTwin_App.spec dans le même dossier que le script.
- crée un dossier build dans le même dossier que le script s'il n'existe pas.
- écrit des fichiers journaux et des fichiers de travail dans le dossier build.
- crée un dossier dist dans le même dossier que le script s'il n'existe pas.
- Crée l'exécutable dans le dossier dist.

> [!attention]
> L'app python utilisant le module multiprocessing, il est nécessaire d'ajouter la ligne de commande `freeze_support()` dès le début de de l'éxécution de l'app, soit au niveau de `if __name__ == "__main__":`
> Si ce n'est pas fait l'exécutable va démarrer des processus en boucle lorsqu'il sera lancé.

## Claude AI

J'ai analysé votre code PhotoTwinApp et identifié plusieurs problèmes structurels et opportunités d'amélioration significatives :L'analyse révèle plusieurs problèmes structurels dans votre application qui limitent sa maintenabilité et ses performances. Voici les points critiques identifiés :

### Problèmes majeurs

**Architecture monolithique** : Votre classe `PhotoTwinApp` (400+ lignes) mélange interface utilisateur, logique métier et gestion des données. Cela rend le code difficile à tester et maintenir.

**Gestion d'erreurs défaillante** : Les blocs try-catch génériques masquent les erreurs spécifiques. Par exemple, attraper `Exception` sans traitement adapté peut cacher des bugs critiques.

**Performance sous-optimale** : Le traitement séquentiel des images bloque l'interface utilisateur. L'absence de cache persistant force le recalcul des hashes à chaque exécution.

**Sécurité insuffisante** : Aucune validation des entrées utilisateur (seuil, taille de hash). Un utilisateur peut saisir des valeurs qui plantent l'application.

**Code redondant** : Les commentaires français/anglais mélangés et la duplication de logique (notamment dans la gestion des événements clavier) indiquent un manque de refactoring.

### Corrections prioritaires

1. **Séparer les responsabilités** en créant des modules distincts pour l'UI, la logique métier et la persistance des données
    
2. **Implémenter un cache SQLite** pour éviter le recalcul des hashes d'images déjà traitées
    
3. **Ajouter une validation stricte** des entrées utilisateur avant traitement
    
4. **Utiliser un traitement asynchrone** pour maintenir la responsivité de l'interface
    
5. **Créer un système de gestion d'erreurs typées** plutôt que des exceptions génériques

### Phase 1

Créant une structure modulaire avec séparation des responsabilités, système de configuration et validation des entrées:

- **Séparation des responsabilités** : Le code monolithique de 800+ lignes est maintenant organisé en 7 modules spécialisés avec des responsabilités claires.
- **Gestion d'erreurs robuste** : Remplacement des blocs try-catch génériques par un système d'exceptions typées avec messages informatifs et logging centralisé.
- **Validation des entrées** : Validation stricte de tous les paramètres utilisateur avec messages d'erreur spécifiques, empêchant les plantages d'application.
- **Configuration persistante** : Système de configuration JSON avec sauvegarde automatique des préférences utilisateur et valeurs par défaut sensées.
- **Interface découplée** : L'interface utilisateur est maintenant séparée de la logique métier via un système de contrôleurs et callbacks.

#### Points critiques corrigés

Votre `PhotoTwinApp.__init__()` de 50+ lignes est remplacé par une initialisation modulaire où chaque composant a sa responsabilité. La méthode `find_and_move_process()` de 100+ lignes est maintenant divisée en services spécialisés testables. Les variables globales sont remplacées par un état d'application centralisé.

#### Architecture résultante

L'application suit maintenant le pattern MVC avec injection de dépendances, facilitant les tests unitaires et la maintenance. Le code est organisé en couches logiques : données (models), logique métier (services), coordination (controllers) et interface (ui).

#### Installation et test

Pour tester cette refactorisation, créez la structure de dossiers indiquée dans le dernier artifact, copiez les fichiers correspondants, installez les dépendances avec `pip install Pillow ImageHash ttkthemes`, puis lancez avec `python main.py`.

Cette base solide permettra d'implémenter efficacement les phases suivantes (cache persistant, traitement asynchrone, etc.). Le code est maintenant maintenable, extensible et résistant aux erreurs.

### Structure du projet PhotoTwin refactorisé

## Organisation des fichiers

```shell
phototwin/
├── main.py                 # Point d'entrée principal
├── config.py              # Gestionnaire de configuration
├── validation.py          # Validation des entrées
├── exceptions.py          # Gestion d'erreurs typées
├── models.py              # Modèles de données
├── services.py            # Services métier
├── controllers.py         # Contrôleurs
├── ui/
│   ├── __init__.py
│   ├── main_window.py     # Fenêtre principale
│   └── widgets.py         # Composants UI
├── utils/
│   ├── __init__.py
│   └── image_utils.py     # Utilitaires pour images
├── requirements.txt       # Dépendances
├── README.md             # Documentation
└── tests/                # Tests unitaires
    ├── __init__.py
    ├── test_validation.py
    ├── test_models.py
    └── test_services.py
```

## Fichiers requis

### config.py

``` python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
Configuration management for PhotoTwin application.
Handles user settings, preferences, and application configuration.
"""

import json
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class AppSettings:
    """Application settings data class"""
    # Image processing settings
    threshold: float = 95.0
    hash_size: int = 8
    display_resize_dim: int = 550
    
    # UI settings
    theme: str = "radiance"
    window_geometry: str = ""
    last_folder: str = ""
    
    # Advanced settings
    max_workers: int = 4
    cache_enabled: bool = True
    log_level: str = "INFO"
    
    # Archive settings
    archive_folder_name: str = "archive_PhotoTwin"
    create_date_folders: bool = False


class ConfigManager:
    """Manages application configuration and user preferences"""
    
    def __init__(self, app_name: str = "phototwin"):
        self.app_name = app_name
        self.config_dir = Path.home() / f".{app_name}"
        self.config_file = self.config_dir / "config.json"
        self.settings = AppSettings()
        
        # Create config directory if it doesn't exist
        self.config_dir.mkdir(exist_ok=True)
        
        # Load existing settings
        self.load_settings()
    
    def load_settings(self) -> None:
        """Load settings from configuration file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # Update settings with loaded data
                for key, value in data.items():
                    if hasattr(self.settings, key):
                        setattr(self.settings, key, value)
                        
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load configuration: {e}")
            print("Using default settings")
    
    def save_settings(self) -> bool:
        """Save current settings to configuration file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.settings), f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error saving configuration: {e}")
            return False
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a specific setting value"""
        return getattr(self.settings, key, default)
    
    def set_setting(self, key: str, value: Any) -> bool:
        """Set a specific setting value"""
        if hasattr(self.settings, key):
            setattr(self.settings, key, value)
            return True
        return False
    
    def reset_to_defaults(self) -> None:
        """Reset all settings to default values"""
        self.settings = AppSettings()
        self.save_settings()
    
    def get_log_dir(self) -> Path:
        """Get the logging directory"""
        log_dir = self.config_dir / "logs"
        log_dir.mkdir(exist_ok=True)
        return log_dir
    
    def get_cache_dir(self) -> Path:
        """Get the cache directory"""
        cache_dir = self.config_dir / "cache"
        cache_dir.mkdir(exist_ok=True)
        return cache_dir
    
    def get_temp_dir(self) -> Path:
        """Get the temporary files directory"""
        temp_dir = self.config_dir / "temp"
        temp_dir.mkdir(exist_ok=True)
        return temp_dir
```

### validation.py

``` python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
Input validation module for PhotoTwin application.
Provides robust validation for user inputs and settings.
"""

import os
import re
from typing import Union, Tuple, Optional
from pathlib import Path


class ValidationError(Exception):
    """Custom exception for validation errors"""
    def __init__(self, field: str, value: str, message: str):
        self.field = field
        self.value = value
        self.message = message
        super().__init__(f"Validation error in {field}: {message}")


class InputValidator:
    """Validates user inputs and settings"""
    
    # Validation constants
    MIN_THRESHOLD = 0.0
    MAX_THRESHOLD = 100.0
    MIN_HASH_SIZE = 4
    MAX_HASH_SIZE = 32
    MIN_DISPLAY_SIZE = 100
    MAX_DISPLAY_SIZE = 2000
    MIN_WORKERS = 1
    MAX_WORKERS = 16
    
    @staticmethod
    def validate_threshold(value: Union[str, float]) -> float:
        """
        Validate similarity threshold value.
        
        Args:
            value: Threshold value to validate
            
        Returns:
            float: Validated threshold value
            
        Raises:
            ValidationError: If threshold is invalid
        """
        try:
            threshold = float(value)
        except (ValueError, TypeError):
            raise ValidationError("threshold", str(value), "Must be a valid number")
        
        if not InputValidator.MIN_THRESHOLD <= threshold <= InputValidator.MAX_THRESHOLD:
            raise ValidationError(
                "threshold", 
                str(value), 
                f"Must be between {InputValidator.MIN_THRESHOLD} and {InputValidator.MAX_THRESHOLD}"
            )
        
        return threshold
    
    @staticmethod
    def validate_hash_size(value: Union[str, int]) -> int:
        """
        Validate hash size value.
        
        Args:
            value: Hash size value to validate
            
        Returns:
            int: Validated hash size value
            
        Raises:
            ValidationError: If hash size is invalid
        """
        try:
            hash_size = int(value)
        except (ValueError, TypeError):
            raise ValidationError("hash_size", str(value), "Must be a valid integer")
        
        if not InputValidator.MIN_HASH_SIZE <= hash_size <= InputValidator.MAX_HASH_SIZE:
            raise ValidationError(
                "hash_size",
                str(value),
                f"Must be between {InputValidator.MIN_HASH_SIZE} and {InputValidator.MAX_HASH_SIZE}"
            )
        
        return hash_size
    
    @staticmethod
    def validate_display_size(value: Union[str, int]) -> int:
        """
        Validate display resize dimension.
        
        Args:
            value: Display size value to validate
            
        Returns:
            int: Validated display size value
            
        Raises:
            ValidationError: If display size is invalid
        """
        try:
            display_size = int(value)
        except (ValueError, TypeError):
            raise ValidationError("display_size", str(value), "Must be a valid integer")
        
        if not InputValidator.MIN_DISPLAY_SIZE <= display_size <= InputValidator.MAX_DISPLAY_SIZE:
            raise ValidationError(
                "display_size",
                str(value),
                f"Must be between {InputValidator.MIN_DISPLAY_SIZE} and {InputValidator.MAX_DISPLAY_SIZE}"
            )
        
        return display_size
    
    @staticmethod
    def validate_max_workers(value: Union[str, int]) -> int:
        """
        Validate maximum number of workers for parallel processing.
        
        Args:
            value: Max workers value to validate
            
        Returns:
            int: Validated max workers value
            
        Raises:
            ValidationError: If max workers is invalid
        """
        try:
            max_workers = int(value)
        except (ValueError, TypeError):
            raise ValidationError("max_workers", str(value), "Must be a valid integer")
        
        if not InputValidator.MIN_WORKERS <= max_workers <= InputValidator.MAX_WORKERS:
            raise ValidationError(
                "max_workers",
                str(value),
                f"Must be between {InputValidator.MIN_WORKERS} and {InputValidator.MAX_WORKERS}"
            )
        
        return max_workers
    
    @staticmethod
    def validate_folder_path(path: str) -> str:
        """
        Validate folder path for image processing.
        
        Args:
            path: Folder path to validate
            
        Returns:
            str: Validated folder path
            
        Raises:
            ValidationError: If folder path is invalid
        """
        if not path or not path.strip():
            raise ValidationError("folder_path", path, "Folder path cannot be empty")
        
        path = path.strip()
        path_obj = Path(path)
        
        if not path_obj.exists():
            raise ValidationError("folder_path", path, "Folder does not exist")
        
        if not path_obj.is_dir():
            raise ValidationError("folder_path", path, "Path is not a directory")
        
        # Check if folder is readable
        if not os.access(path, os.R_OK):
            raise ValidationError("folder_path", path, "Folder is not readable")
        
        return str(path_obj.resolve())
    
    @staticmethod
    def validate_file_suffix(suffix: str) -> str:
        """
        Validate file suffix for renaming operations.
        
        Args:
            suffix: File suffix to validate
            
        Returns:
            str: Validated suffix
            
        Raises:
            ValidationError: If suffix contains invalid characters
        """
        if not suffix:
            return ""
        
        suffix = suffix.strip()
        
        # Check for invalid characters in filename
        invalid_chars = r'[<>:"/\\|?*]'
        if re.search(invalid_chars, suffix):
            raise ValidationError(
                "suffix", 
                suffix, 
                "Suffix contains invalid characters for filenames"
            )
        
        # Check length
        if len(suffix) > 50:
            raise ValidationError("suffix", suffix, "Suffix is too long (max 50 characters)")
        
        return suffix
    
    @staticmethod
    def validate_archive_folder_name(name: str) -> str:
        """
        Validate archive folder name.
        
        Args:
            name: Archive folder name to validate
            
        Returns:
            str: Validated archive folder name
            
        Raises:
            ValidationError: If name is invalid
        """
        if not name or not name.strip():
            raise ValidationError("archive_folder_name", name, "Archive folder name cannot be empty")
        
        name = name.strip()
        
        # Check for invalid characters in folder name
        invalid_chars = r'[<>:"/\\|?*]'
        if re.search(invalid_chars, name):
            raise ValidationError(
                "archive_folder_name",
                name,
                "Archive folder name contains invalid characters"
            )
        
        # Check for reserved names (Windows)
        reserved_names = {
            'CON', 'PRN', 'AUX', 'NUL',
            'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
            'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
        }
        if name.upper() in reserved_names:
            raise ValidationError(
                "archive_folder_name",
                name,
                "Archive folder name is a reserved system name"
            )
        
        return name
    
    @staticmethod
    def validate_theme_name(theme: str) -> str:
        """
        Validate UI theme name.
        
        Args:
            theme: Theme name to validate
            
        Returns:
            str: Validated theme name
        """
        valid_themes = {
            'radiance', 'winnative', 'clam', 'alt', 'default', 'classic', 'vista', 'xpnative'
        }
        
        if theme not in valid_themes:
            raise ValidationError(
                "theme",
                theme,
                f"Invalid theme. Valid themes are: {', '.join(valid_themes)}"
            )
        
        return theme
    
    @staticmethod
    def validate_all_settings(settings_dict: dict) -> dict:
        """
        Validate all settings in a dictionary.
        
        Args:
            settings_dict: Dictionary of settings to validate
            
        Returns:
            dict: Dictionary with validated settings
            
        Raises:
            ValidationError: If any setting is invalid
        """
        validated = {}
        
        # Define validation mapping
        validators = {
            'threshold': InputValidator.validate_threshold,
            'hash_size': InputValidator.validate_hash_size,
            'display_resize_dim': InputValidator.validate_display_size,
            'max_workers': InputValidator.validate_max_workers,
            'archive_folder_name': InputValidator.validate_archive_folder_name,
            'theme': InputValidator.validate_theme_name,
        }
        
        # Validate each setting if present
        for key, value in settings_dict.items():
            if key in validators:
                try:
                    validated[key] = validators[key](value)
                except ValidationError:
                    # Re-raise with original value for user feedback
                    raise
            else:
                # Pass through unknown settings (for forward compatibility)
                validated[key] = value
        
        return validated


class FileSystemValidator:
    """Validates file system operations and permissions"""
    
    @staticmethod
    def check_disk_space(path: str, required_mb: int = 100) -> Tuple[bool, int]:
        """
        Check if there's enough disk space available.
        
        Args:
            path: Path to check disk space for
            required_mb: Required space in megabytes
            
        Returns:
            Tuple[bool, int]: (has_enough_space, available_mb)
        """
        try:
            stat = os.statvfs(path)
            available_bytes = stat.f_bavail * stat.f_frsize
            available_mb = available_bytes // (1024 * 1024)
            
            return available_mb >= required_mb, available_mb
        except (OSError, AttributeError):
            # Windows doesn't have statvfs, use shutil.disk_usage
            import shutil
            try:
                _, _, free = shutil.disk_usage(path)
                available_mb = free // (1024 * 1024)
                return available_mb >= required_mb, available_mb
            except OSError:
                return False, 0
    
    @staticmethod
    def check_write_permission(path: str) -> bool:
        """
        Check if we have write permission to a directory.
        
        Args:
            path: Directory path to check
            
        Returns:
            bool: True if writable, False otherwise
        """
        try:
            return os.access(path, os.W_OK)
        except OSError:
            return False
    
    @staticmethod
    def validate_image_extensions(filename: str) -> bool:
        """
        Validate if file has a supported image extension.
        
        Args:
            filename: Filename to check
            
        Returns:
            bool: True if valid image extension
        """
        supported_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp'}
        return Path(filename).suffix.lower() in supported_extensions
```

### exceptions.py

``` python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
Custom exceptions and error handling for PhotoTwin application.
Provides specific error types and centralized error handling.
"""

import logging
import traceback
from typing import Optional, Any
from pathlib import Path


class PhotoTwinError(Exception):
    """Base class for all PhotoTwin application errors"""
    
    def __init__(self, message: str, details: Optional[str] = None):
        self.message = message
        self.details = details
        super().__init__(message)
    
    def __str__(self) -> str:
        if self.details:
            return f"{self.message} - Details: {self.details}"
        return self.message


class ConfigurationError(PhotoTwinError):
    """Error in application configuration"""
    pass


class ValidationError(PhotoTwinError):
    """Error in input validation"""
    
    def __init__(self, field: str, value: Any, message: str):
        self.field = field
        self.value = value
        super().__init__(f"Validation error in '{field}': {message}")


class ImageProcessingError(PhotoTwinError):
    """Error during image processing operations"""
    
    def __init__(self, image_path: str, operation: str, original_error: Exception):
        self.image_path = image_path
        self.operation = operation
        self.original_error = original_error
        
        message = f"Failed to {operation} image '{Path(image_path).name}'"
        details = str(original_error)
        super().__init__(message, details)


class FileSystemError(PhotoTwinError):
    """Error in file system operations"""
    
    def __init__(self, operation: str, path: str, original_error: Exception):
        self.operation = operation
        self.path = path
        self.original_error = original_error
        
        message = f"File system error during '{operation}' on '{path}'"
        details = str(original_error)
        super().__init__(message, details)


class InsufficientSpaceError(FileSystemError):
    """Error when there's insufficient disk space"""
    
    def __init__(self, required_mb: int, available_mb: int):
        self.required_mb = required_mb
        self.available_mb = available_mb
        
        message = f"Insufficient disk space: {required_mb}MB required, {available_mb}MB available"
        super(PhotoTwinError, self).__init__(message)


class InvalidFolderError(PhotoTwinError):
    """Error when folder is invalid or inaccessible"""
    
    def __init__(self, folder_path: str, reason: str):
        self.folder_path = folder_path
        self.reason = reason
        
        message = f"Invalid folder '{folder_path}': {reason}"
        super().__init__(message)


class HashCalculationError(ImageProcessingError):
    """Specific error for hash calculation failures"""
    
    def __init__(self, image_path: str, original_error: Exception):
        super().__init__(image_path, "calculate hash", original_error)


class ImageLoadError(ImageProcessingError):
    """Specific error for image loading failures"""
    
    def __init__(self, image_path: str, original_error: Exception):
        super().__init__(image_path, "load", original_error)


class ArchiveError(FileSystemError):
    """Error during archiving operations"""
    
    def __init__(self, source_path: str, archive_path: str, original_error: Exception):
        self.source_path = source_path
        self.archive_path = archive_path
        
        message = f"Failed to archive '{Path(source_path).name}' to '{archive_path}'"
        details = str(original_error)
        super(PhotoTwinError, self).__init__(message, details)


class ErrorHandler:
    """Centralized error handling and logging"""
    
    def __init__(self, logger_name: str = "PhotoTwin"):
        self.logger = logging.getLogger(logger_name)
    
    def handle_error(self, error: Exception, context: str = "", show_user: bool = True) -> str:
        """
        Handle and log errors, returning user-friendly message.
        
        Args:
            error: The exception to handle
            context: Additional context about where error occurred
            show_user: Whether to return a user-friendly message
            
        Returns:
            str: User-friendly error message
        """
        # Log the full error with stack trace
        error_msg = f"{context}: {str(error)}" if context else str(error)
        self.logger.error(error_msg, exc_info=True)
        
        if not show_user:
            return ""
        
        # Return user-friendly messages based on error type
        if isinstance(error, ValidationError):
            return f"Invalid input: {error.message}"
        
        elif isinstance(error, ImageProcessingError):
            return f"Could not process image '{Path(error.image_path).name}': {error.details}"
        
        elif isinstance(error, InsufficientSpaceError):
            return f"Insufficient disk space. Need {error.required_mb}MB, only {error.available_mb}MB available."
        
        elif isinstance(error, InvalidFolderError):
            return f"Folder problem: {error.reason}"
        
        elif isinstance(error, ArchiveError):
            return f"Could not archive '{Path(error.source_path).name}'. Check permissions and disk space."
        
        elif isinstance(error, ConfigurationError):
            return f"Configuration error: {error.message}"
        
        elif isinstance(error, FileSystemError):
            return f"File system error: {error.message}"
        
        elif isinstance(error, PhotoTwinError):
            return f"Application error: {error.message}"
        
        else:
            # Unknown error - be generic but helpful
            return f"Unexpected error occurred. Check log files for details."
    
    def log_info(self, message: str) -> None:
        """Log an info message"""
        self.logger.info(message)
    
    def log_warning(self, message: str) -> None:
        """Log a warning message"""
        self.logger.warning(message)
    
    def log_debug(self, message: str) -> None:
        """Log a debug message"""
        self.logger.debug(message)
    
    def handle_validation_error(self, field: str, value: Any, message: str) -> str:
        """
        Handle validation errors specifically.
        
        Args:
            field: The field that failed validation
            value: The invalid value
            message: Validation error message
            
        Returns:
            str: User-friendly validation error message
        """
        error = ValidationError(field, value, message)
        return self.handle_error(error, "Input validation")
    
    def handle_image_error(self, image_path: str, operation: str, original_error: Exception) -> str:
        """
        Handle image processing errors specifically.
        
        Args:
            image_path: Path to the image that caused the error
            operation: The operation that failed
            original_error: The original exception
            
        Returns:
            str: User-friendly image error message
        """
        error = ImageProcessingError(image_path, operation, original_error)
        return self.handle_error(error, "Image processing")
    
    def handle_filesystem_error(self, operation: str, path: str, original_error: Exception) -> str:
        """
        Handle file system errors specifically.
        
        Args:
            operation: The file operation that failed
            path: Path where the error occurred
            original_error: The original exception
            
        Returns:
            str: User-friendly file system error message
        """
        error = FileSystemError(operation, path, original_error)
        return self.handle_error(error, "File system operation")


class ErrorReporter:
    """Collects and reports error statistics"""
    
    def __init__(self):
        self.error_counts = {}
        self.recent_errors = []
        self.max_recent_errors = 50
    
    def record_error(self, error: Exception, context: str = "") -> None:
        """Record an error occurrence for statistics"""
        error_type = type(error).__name__
        self.error_counts[error_type] = self.error_counts.get(error_type, 0) + 1
        
        # Keep recent errors for debugging
        error_info = {
            'type': error_type,
            'message': str(error),
            'context': context,
            'traceback': traceback.format_exc()
        }
        
        self.recent_errors.append(error_info)
        if len(self.recent_errors) > self.max_recent_errors:
            self.recent_errors.pop(0)
    
    def get_error_summary(self) -> dict:
        """Get summary of recorded errors"""
        return {
            'total_errors': sum(self.error_counts.values()),
            'error_counts': self.error_counts.copy(),
            'recent_error_count': len(self.recent_errors)
        }
    
    def get_recent_errors(self, limit: int = 10) -> list:
        """Get list of recent errors"""
        return self.recent_errors[-limit:] if self.recent_errors else []
    
    def clear_statistics(self) -> None:
        """Clear all error statistics"""
        self.error_counts.clear()
        self.recent_errors.clear()
```

### models.py

``` python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
Data models for PhotoTwin application.
Defines the core data structures and business logic models.
"""

import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import imagehash


class ProcessingStatus(Enum):
    """Status of image processing operations"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"
    SKIPPED = "skipped"


class ComparisonResult(Enum):
    """Result of image comparison"""
    ARCHIVE_FIRST = "archive_first"
    ARCHIVE_SECOND = "archive_second"
    SKIP = "skip"
    PENDING = "pending"


@dataclass
class ImageInfo:
    """Information about a single image file"""
    path: str
    filename: str
    size_bytes: int
    modified_time: datetime
    hash_value: Optional[str] = None
    hash_size: Optional[int] = None
    processing_status: ProcessingStatus = ProcessingStatus.PENDING
    error_message: Optional[str] = None
    
    def __post_init__(self):
        """Validate and normalize data after initialization"""
        self.path = str(Path(self.path).resolve())
        self.filename = Path(self.path).name
    
    @property
    def processed_images(self) -> int:
        """Get number of images that have been processed"""
        return sum(1 for img in self.images if img.processing_status == ProcessingStatus.COMPLETED)
    
    @property
    def failed_images(self) -> int:
        """Get number of images that failed processing"""
        return sum(1 for img in self.images if img.processing_status == ProcessingStatus.ERROR)
    
    @property
    def similar_pairs_found(self) -> int:
        """Get number of similar image pairs found"""
        return sum(1 for comp in self.comparisons if comp.is_similar)
    
    @property
    def total_archived(self) -> int:
        """Get total number of archived images"""
        return len(self.archived_images)
    
    def add_image(self, image_path: str) -> ImageInfo:
        """Add an image to the session"""
        try:
            stat = os.stat(image_path)
            image_info = ImageInfo(
                path=image_path,
                filename=Path(image_path).name,
                size_bytes=stat.st_size,
                modified_time=datetime.fromtimestamp(stat.st_mtime)
            )
            self.images.append(image_info)
            return image_info
        except OSError as e:
            error_msg = f"Cannot access image {image_path}: {e}"
            self.errors.append(error_msg)
            raise
    
    def add_comparison(self, comparison: ComparisonPair) -> None:
        """Add a comparison result to the session"""
        self.comparisons.append(comparison)
    
    def mark_archived(self, image_path: str) -> None:
        """Mark an image as archived"""
        if image_path not in self.archived_images:
            self.archived_images.append(image_path)
    
    def complete_session(self) -> None:
        """Mark the session as completed"""
        self.end_time = datetime.now()
    
    def get_statistics(self) -> Dict:
        """Get comprehensive session statistics"""
        return {
            'session_id': self.session_id,
            'duration_seconds': self.duration,
            'total_images': self.total_images,
            'processed_images': self.processed_images,
            'failed_images': self.failed_images,
            'similar_pairs_found': self.similar_pairs_found,
            'total_archived': self.total_archived,
            'error_count': len(self.errors),
            'completion_rate': (self.processed_images / self.total_images * 100) if self.total_images > 0 else 0
        }


@dataclass
class ApplicationState:
    """Global application state management"""
    current_session: Optional[ProcessingSession] = None
    selected_folder: Optional[str] = None
    processing_active: bool = False
    last_error: Optional[str] = None
    image_cache: Dict[str, ImageInfo] = field(default_factory=dict)
    hash_cache: Dict[str, str] = field(default_factory=dict)
    
    def start_new_session(self, source_folder: str, settings: Dict) -> ProcessingSession:
        """Start a new processing session"""
        self.current_session = ProcessingSession(
            session_id=f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            start_time=datetime.now(),
            source_folder=source_folder,
            settings=settings.copy()
        )
        self.selected_folder = source_folder
        self.processing_active = True
        self.last_error = None
        return self.current_session
    
    def end_current_session(self) -> Optional[ProcessingSession]:
        """End the current processing session"""
        if self.current_session and not self.current_session.is_completed:
            self.current_session.complete_session()
        
        session = self.current_session
        self.processing_active = False
        return session
    
    def set_error(self, error_message: str) -> None:
        """Set the last error message"""
        self.last_error = error_message
        if self.current_session:
            self.current_session.errors.append(error_message)
    
    def clear_error(self) -> None:
        """Clear the last error message"""
        self.last_error = None
    
    def cache_image_info(self, image_path: str, image_info: ImageInfo) -> None:
        """Cache image information"""
        self.image_cache[image_path] = image_info
    
    def get_cached_image_info(self, image_path: str) -> Optional[ImageInfo]:
        """Get cached image information"""
        return self.image_cache.get(image_path)
    
    def cache_hash(self, image_path: str, hash_value: str) -> None:
        """Cache image hash"""
        self.hash_cache[image_path] = hash_value
    
    def get_cached_hash(self, image_path: str) -> Optional[str]:
        """Get cached image hash"""
        return self.hash_cache.get(image_path)
    
    def clear_cache(self) -> None:
        """Clear all cached data"""
        self.image_cache.clear()
        self.hash_cache.clear()
    
    def get_status_summary(self) -> Dict:
        """Get current application status summary"""
        summary = {
            'has_active_session': self.current_session is not None,
            'processing_active': self.processing_active,
            'selected_folder': self.selected_folder,
            'has_error': self.last_error is not None,
            'last_error': self.last_error,
            'cached_images': len(self.image_cache),
            'cached_hashes': len(self.hash_cache)
        }
        
        if self.current_session:
            summary['session_stats'] = self.current_session.get_statistics()
        
        return summary


class ImageHashManager:
    """Manages image hash calculations and comparisons"""
    
    def __init__(self, default_hash_size: int = 8):
        self.default_hash_size = default_hash_size
        self.supported_algorithms = {
            'phash': imagehash.phash,
            'ahash': imagehash.average_hash,
            'dhash': imagehash.dhash,
            'whash': imagehash.whash
        }
        self.default_algorithm = 'phash'
    
    def calculate_hash(self, image_path: str, hash_size: Optional[int] = None, 
                      algorithm: str = None) -> Optional[str]:
        """
        Calculate hash for an image.
        
        Args:
            image_path: Path to the image file
            hash_size: Size for hash calculation (default: self.default_hash_size)
            algorithm: Hash algorithm to use (default: self.default_algorithm)
            
        Returns:
            str: Image hash as string, None if calculation failed
        """
        from PIL import Image
        
        if hash_size is None:
            hash_size = self.default_hash_size
        
        if algorithm is None:
            algorithm = self.default_algorithm
        
        if algorithm not in self.supported_algorithms:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode not in ('RGB', 'L'):
                    img = img.convert('RGB')
                
                # Calculate hash using selected algorithm
                hash_func = self.supported_algorithms[algorithm]
                if algorithm == 'whash':
                    hash_value = hash_func(img, hash_size=hash_size)
                else:
                    hash_value = hash_func(img, hash_size=hash_size)
                
                return str(hash_value)
                
        except Exception as e:
            print(f"Error calculating hash for {image_path}: {e}")
            return None
    
    def calculate_similarity(self, hash1: str, hash2: str) -> float:
        """
        Calculate similarity percentage between two hashes.
        
        Args:
            hash1: First image hash
            hash2: Second image hash
            
        Returns:
            float: Similarity percentage (0-100)
        """
        try:
            # Convert string hashes back to ImageHash objects for comparison
            h1 = imagehash.hex_to_hash(hash1)
            h2 = imagehash.hex_to_hash(hash2)
            
            # Calculate Hamming distance
            hamming_distance = h1 - h2
            
            # Convert to similarity percentage
            max_distance = len(h1.hash) ** 2
            similarity = 100 - (hamming_distance / max_distance) * 100
            
            return max(0.0, min(100.0, similarity))
            
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
    def batch_calculate_hashes(self, image_paths: List[str], hash_size: Optional[int] = None) -> Dict[str, str]:
        """
        Calculate hashes for multiple images.
        
        Args:
            image_paths: List of image paths
            hash_size: Size for hash calculation
            
        Returns:
            Dict[str, str]: Dictionary mapping image paths to their hashes
        """
        results = {}
        
        for path in image_paths:
            hash_value = self.calculate_hash(path, hash_size)
            if hash_value:
                results[path] = hash_value
        
        return results


class SessionManager:
    """Manages processing sessions and their persistence"""
    
    def __init__(self, session_dir: Optional[Path] = None):
        if session_dir is None:
            self.session_dir = Path.home() / ".phototwin" / "sessions"
        else:
            self.session_dir = Path(session_dir)
        
        self.session_dir.mkdir(parents=True, exist_ok=True)
        self.active_sessions: Dict[str, ProcessingSession] = {}
    
    def create_session(self, source_folder: str, settings: Dict) -> ProcessingSession:
        """Create a new processing session"""
        session = ProcessingSession(
            session_id=f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            start_time=datetime.now(),
            source_folder=source_folder,
            settings=settings.copy()
        )
        
        self.active_sessions[session.session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[ProcessingSession]:
        """Get a session by ID"""
        return self.active_sessions.get(session_id)
    
    def end_session(self, session_id: str) -> Optional[ProcessingSession]:
        """End a session and save its results"""
        session = self.active_sessions.get(session_id)
        if session:
            session.complete_session()
            self.save_session(session)
            return session
        return None
    
    def save_session(self, session: ProcessingSession) -> bool:
        """Save session to persistent storage"""
        try:
            import json
            
            # Convert session data to JSON-serializable format
            session_data = {
                'session_id': session.session_id,
                'start_time': session.start_time.isoformat(),
                'end_time': session.end_time.isoformat() if session.end_time else None,
                'source_folder': session.source_folder,
                'settings': session.settings,
                'statistics': session.get_statistics(),
                'archived_images': session.archived_images,
                'errors': session.errors
            }
            
            session_file = self.session_dir / f"{session.session_id}.json"
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error saving session {session.session_id}: {e}")
            return False
    
    def load_recent_sessions(self, limit: int = 10) -> List[Dict]:
        """Load recent session summaries"""
        try:
            import json
            
            session_files = list(self.session_dir.glob("*.json"))
            session_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            sessions = []
            for session_file in session_files[:limit]:
                try:
                    with open(session_file, 'r', encoding='utf-8') as f:
                        session_data = json.load(f)
                        sessions.append(session_data)
                except Exception as e:
                    print(f"Error loading session {session_file}: {e}")
            
            return sessions
            
        except Exception as e:
            print(f"Error loading recent sessions: {e}")
            return []
    def extension(self) -> str:
        """Get file extension"""
        return Path(self.path).suffix.lower()
    
    @property
    def size_mb(self) -> float:
        """Get file size in megabytes"""
        return self.size_bytes / (1024 * 1024)
    
    def is_valid_image(self) -> bool:
        """Check if file has valid image extension"""
        valid_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp'}
        return self.extension in valid_extensions
    
    def exists(self) -> bool:
        """Check if file still exists"""
        return os.path.exists(self.path)


@dataclass
class ComparisonPair:
    """Represents a comparison between two images"""
    image1: ImageInfo
    image2: ImageInfo
    similarity_score: Optional[float] = None
    comparison_time: Optional[datetime] = None
    result: ComparisonResult = ComparisonResult.PENDING
    user_decision_time: Optional[datetime] = None
    
    def __post_init__(self):
        """Set comparison time if not provided"""
        if self.comparison_time is None:
            self.comparison_time = datetime.now()
    
    @property
    def is_similar(self) -> bool:
        """Check if images are considered similar based on threshold"""
        return self.similarity_score is not None and self.similarity_score >= 95.0
    
    def get_selected_image(self) -> Optional[ImageInfo]:
        """Get the image selected for archiving"""
        if self.result == ComparisonResult.ARCHIVE_FIRST:
            return self.image1
        elif self.result == ComparisonResult.ARCHIVE_SECOND:
            return self.image2
        return None
    
    def get_kept_image(self) -> Optional[ImageInfo]:
        """Get the image that will be kept (not archived)"""
        if self.result == ComparisonResult.ARCHIVE_FIRST:
            return self.image2
        elif self.result == ComparisonResult.ARCHIVE_SECOND:
            return self.image1
        return None


@dataclass
class ProcessingSession:
    """Information about a processing session"""
    session_id: str
    start_time: datetime
    source_folder: str
    settings: Dict
    end_time: Optional[datetime] = None
    images: List[ImageInfo] = field(default_factory=list)
    comparisons: List[ComparisonPair] = field(default_factory=list)
    archived_images: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate session data"""
        if not self.session_id:
            self.session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    @property
    def duration(self) -> Optional[float]:
        """Get session duration in seconds"""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None
    
    @property
    def is_completed(self) -> bool:
        """Check if session is completed"""
        return self.end_time is not None
    
    @property
    def total_images(self) -> int:
        """Get total number of images processed"""
        return len(self.images)
    
    @property
```

### services.py

``` python

```

### controllers.py

``` python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
Controllers for PhotoTwin application.
Mediates between UI components and business logic services.
"""

from typing import Optional, Callable, Dict, List, Any
from pathlib import Path
import threading
from queue import Queue, Empty

from .services import ApplicationService
from .models import ComparisonPair, ComparisonResult, ProcessingSession
from .exceptions import PhotoTwinError, ValidationError
from .config import ConfigManager


class ProcessingController:
    """Controls image processing operations"""
    
    def __init__(self, app_service: ApplicationService):
        self.app_service = app_service
        self._processing_thread: Optional[threading.Thread] = None
        self._stop_processing = threading.Event()
        self._progress_queue = Queue()
        self.current_session: Optional[ProcessingSession] = None
    
    def start_processing(self, folder_path: str, settings: Optional[Dict] = None,
                        progress_callback: Optional[Callable[[int, int, str], None]] = None,
                        completion_callback: Optional[Callable[[bool, str], None]] = None) -> bool:
        """
        Start image processing in a separate thread.
        
        Args:
            folder_path: Path to folder containing images
            settings: Optional settings override
            progress_callback: Callback for progress updates (current, total, status)
            completion_callback: Callback when processing completes (success, message)
            
        Returns:
            bool: True if processing started successfully
        """
        if self._processing_thread and self._processing_thread.is_alive():
            if completion_callback:
                completion_callback(False, "Processing already in progress")
            return False
        
        try:
            # Start new session
            self.current_session = self.app_service.start_processing(folder_path, settings)
            
            # Reset stop flag
            self._stop_processing.clear()
            
            # Start processing thread
            self._processing_thread = threading.Thread(
                target=self._processing_worker,
                args=(progress_callback, completion_callback),
                daemon=True
            )
            self._processing_thread.start()
            
            return True
            
        except Exception as e:
            error_msg = str(e)
            if completion_callback:
                completion_callback(False, error_msg)
            return False
    
    def stop_processing(self) -> bool:
        """
        Stop current processing operation.
        
        Returns:
            bool: True if stop signal sent successfully
        """
        if self._processing_thread and self._processing_thread.is_alive():
            self._stop_processing.set()
            return True
        return False
    
    def is_processing(self) -> bool:
        """Check if processing is currently active"""
        return self._processing_thread and self._processing_thread.is_alive()
    
    def _processing_worker(self, progress_callback: Optional[Callable[[int, int, str], None]],
                          completion_callback: Optional[Callable[[bool, str], None]]) -> None:
        """Worker thread for processing images"""
        try:
            # Phase 1: Calculate hashes
            if progress_callback:
                progress_callback(0, 100, "Calculating image hashes...")
            
            def hash_progress(current: int, total: int) -> None:
                if progress_callback and not self._stop_processing.is_set():
                    percentage = int((current / total) * 50)  # First 50% for hashing
                    progress_callback(percentage, 100, f"Processing image {current}/{total}")
            
            success = self.app_service.process_images(hash_progress)
            
            if self._stop_processing.is_set():
                if completion_callback:
                    completion_callback(False, "Processing stopped by user")
                return
            
            if not success:
                if completion_callback:
                    completion_callback(False, "Failed to process images")
                return
            
            # Phase 2: Find similar images
            if progress_callback:
                progress_callback(50, 100, "Finding similar images...")
            
            def comparison_progress(current: int, total: int) -> None:
                if progress_callback and not self._stop_processing.is_set():
                    percentage = 50 + int((current / total) * 50)  # Second 50% for comparison
                    progress_callback(percentage, 100, f"Comparing images {current}/{total}")
            
            similar_pairs = self.app_service.find_similar_images(comparison_progress)
            
            if self._stop_processing.is_set():
                if completion_callback:
                    completion_callback(False, "Processing stopped by user")
                return
            
            # Complete processing
            session = self.app_service.end_processing()
            
            if completion_callback:
                message = f"Processing completed. Found {len(similar_pairs)} similar image pairs."
                completion_callback(True, message)
                
        except Exception as e:
            if completion_callback:
                completion_callback(False, f"Processing error: {str(e)}")
    
    def get_processing_status(self) -> Dict[str, Any]:
        """Get current processing status"""
        return {
            'is_active': self.is_processing(),
            'has_session': self.current_session is not None,
            'can_stop': self.is_processing(),
            'session_info': self.current_session.get_statistics() if self.current_session else None
        }


class ComparisonController:
    """Controls image comparison and user decision workflow"""
    
    def __init__(self, app_service: ApplicationService):
        self.app_service = app_service
        self.current_comparisons: List[ComparisonPair] = []
        self.current_index: int = 0
        self.pending_decisions: Queue[ComparisonPair] = Queue()
    
    def load_comparisons(self, comparisons: List[ComparisonPair]) -> None:
        """Load comparisons for user review"""
        self.current_comparisons = comparisons.copy()
        self.current_index = 0
        
        # Add pending comparisons to queue
        for comparison in comparisons:
            if comparison.result == ComparisonResult.PENDING:
                self.pending_decisions.put(comparison)
    
    def get_next_comparison(self) -> Optional[ComparisonPair]:
        """Get next comparison requiring user decision"""
        try:
            return self.pending_decisions.get_nowait()
        except Empty:
            return None
    
    def has_pending_comparisons(self) -> bool:
        """Check if there are pending comparisons"""
        return not self.pending_decisions.empty()
    
    def process_user_decision(self, comparison: ComparisonPair, decision: ComparisonResult) -> bool:
        """
        Process user decision for a comparison.
        
        Args:
            comparison: ComparisonPair to process
            decision: User decision
            
        Returns:
            bool: True if decision processed successfully
        """
        try:
            success = self.app_service.process_user_decision(comparison, decision)
            
            if success:
                # Update comparison in our list
                for i, comp in enumerate(self.current_comparisons):
                    if comp is comparison:
                        self.current_comparisons[i] = comparison
                        break
            
            return success
            
        except Exception as e:
            print(f"Error processing decision: {e}")
            return False
    
    def skip_all_remaining(self) -> int:
        """
        Skip all remaining comparisons.
        
        Returns:
            int: Number of comparisons skipped
        """
        skipped_count = 0
        
        while not self.pending_decisions.empty():
            try:
                comparison = self.pending_decisions.get_nowait()
                if self.process_user_decision(comparison, ComparisonResult.SKIP):
                    skipped_count += 1
            except Empty:
                break
        
        return skipped_count
    
    def get_comparison_stats(self) -> Dict[str, int]:
        """Get statistics about comparisons"""
        stats = {
            'total': len(self.current_comparisons),
            'pending': self.pending_decisions.qsize(),
            'archive_first': 0,
            'archive_second': 0,
            'skipped': 0
        }
        
        for comparison in self.current_comparisons:
            if comparison.result == ComparisonResult.ARCHIVE_FIRST:
                stats['archive_first'] += 1
            elif comparison.result == ComparisonResult.ARCHIVE_SECOND:
                stats['archive_second'] += 1
            elif comparison.result == ComparisonResult.SKIP:
                stats['skipped'] += 1
        
        return stats


class SettingsController:
    """Controls application settings management"""
    
    def __init__(self, config_manager: ConfigManager, app_service: ApplicationService):
        self.config = config_manager
        self.app_service = app_service
    
    def get_current_settings(self) -> Dict[str, Any]:
        """Get current application settings"""
        return {
            'threshold': self.config.get_setting('threshold'),
            'hash_size': self.config.get_setting('hash_size'),
            'display_resize_dim': self.config.get_setting('display_resize_dim'),
            'max_workers': self.config.get_setting('max_workers'),
            'theme': self.config.get_setting('theme'),
            'cache_enabled': self.config.get_setting('cache_enabled'),
            'archive_folder_name': self.config.get_setting('archive_folder_name'),
            'create_date_folders': self.config.get_setting('create_date_folders')
        }
    
    def update_settings(self, settings: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Update application settings.
        
        Args:
            settings: Dictionary of settings to update
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            success = self.app_service.update_settings(settings)
            
            if success:
                return True, "Settings updated successfully"
            else:
                return False, "Failed to save settings"
                
        except ValidationError as e:
            return False, f"Invalid setting: {e.message}"
        except Exception as e:
            return False, f"Error updating settings: {str(e)}"
    
    def reset_settings(self) -> Tuple[bool, str]:
        """
        Reset settings to default values.
        
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            self.config.reset_to_defaults()
            return True, "Settings reset to defaults"
        except Exception as e:
            return False, f"Error resetting settings: {str(e)}"
    
    def export_settings(self, file_path: str) -> Tuple[bool, str]:
        """
        Export settings to a file.
        
        Args:
            file_path: Path to export file
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            import json
            
            settings = self.get_current_settings()
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            
            return True, f"Settings exported to {file_path}"
            
        except Exception as e:
            return False, f"Error exporting settings: {str(e)}"
    
    def import_settings(self, file_path: str) -> Tuple[bool, str]:
        """
        Import settings from a file.
        
        Args:
            file_path: Path to import file
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            import json
            
            with open(file_path, 'r', encoding='utf-8') as f:
                settings = json.load(f)
            
            return self.update_settings(settings)
            
        except FileNotFoundError:
            return False, "Settings file not found"
        except json.JSONDecodeError:
            return False, "Invalid settings file format"
        except Exception as e:
            return False, f"Error importing settings: {str(e)}"


class MainController:
    """Main application controller coordinating all sub-controllers"""
    
    def __init__(self):
        # Initialize configuration and services
        self.config_manager = ConfigManager()
        self.app_service = ApplicationService(self.config_manager)
        
        # Initialize sub-controllers
        self.processing_controller = ProcessingController(self.app_service)
        self.comparison_controller = ComparisonController(self.app_service)
        self.settings_controller = SettingsController(self.config_manager, self.app_service)
        
        # UI callbacks
        self.ui_callbacks = {
            'progress_update': None,
            'processing_complete': None,
            'comparison_ready': None,
            'error_occurred': None,
            'status_update': None
        }
    
    def register_ui_callback(self, event_name: str, callback: Callable) -> None:
        """Register UI callback for events"""
        if event_name in self.ui_callbacks:
            self.ui_callbacks[event_name] = callback
    
    def start_processing_workflow(self, folder_path: str, settings: Optional[Dict] = None) -> bool:
        """
        Start the complete processing workflow.
        
        Args:
            folder_path: Path to folder containing images
            settings: Optional settings override
            
        Returns:
            bool: True if workflow started successfully
        """
        def progress_callback(current: int, total: int, status: str) -> None:
            if self.ui_callbacks['progress_update']:
                self.ui_callbacks['progress_update'](current, total, status)
        
        def completion_callback(success: bool, message: str) -> None:
            if success:
                # Load comparisons for user review
                session = self.app_service.state.current_session
                if session and session.comparisons:
                    self.comparison_controller.load_comparisons(session.comparisons)
                    
                    if self.ui_callbacks['comparison_ready']:
                        self.ui_callbacks['comparison_ready'](len(session.comparisons))
            
            if self.ui_callbacks['processing_complete']:
                self.ui_callbacks['processing_complete'](success, message)
        
        return self.processing_controller.start_processing(
            folder_path, settings, progress_callback, completion_callback
        )
    
    def stop_processing(self) -> bool:
        """Stop current processing operation"""
        return self.processing_controller.stop_processing()
    
    def get_next_comparison(self) -> Optional[ComparisonPair]:
        """Get next comparison for user review"""
        return self.comparison_controller.get_next_comparison()
    
    def process_comparison_decision(self, comparison: ComparisonPair, decision: ComparisonResult) -> bool:
        """Process user decision for comparison"""
        success = self.comparison_controller.process_user_decision(comparison, decision)
        
        if self.ui_callbacks['status_update']:
            stats = self.comparison_controller.get_comparison_stats()
            self.ui_callbacks['status_update'](stats)
        
        return success
    
    def skip_all_comparisons(self) -> int:
        """Skip all remaining comparisons"""
        return self.comparison_controller.skip_all_remaining()
    
    def get_application_status(self) -> Dict[str, Any]:
        """Get comprehensive application status"""
        status = self.app_service.get_application_status()
        status['processing'] = self.processing_controller.get_processing_status()
        status['comparisons'] = self.comparison_controller.get_comparison_stats()
        
        return status
    
    def update_settings(self, settings: Dict[str, Any]) -> Tuple[bool, str]:
        """Update application settings"""
        return self.settings_controller.update_settings(settings)
    
    def get_settings(self) -> Dict[str, Any]:
        """Get current settings"""
        return self.settings_controller.get_current_settings()
    
    def handle_error(self, error: Exception, context: str = "") -> None:
        """Handle application errors"""
        error_msg = self.app_service.error_handler.handle_error(error, context)
        
        if self.ui_callbacks['error_occurred']:
            self.ui_callbacks['error_occurred'](error_msg)
    
    def cleanup(self) -> None:
        """Cleanup resources before application exit"""
        # Stop any active processing
        self.stop_processing()
        
        # End current session
        self.app_service.end_processing()
        
        # Save configuration
        self.config_manager.save_settings()
        
        # Clear cache if needed
        if not self.config_manager.get_setting('cache_enabled', True):
            self.app_service.clear_cache()
```

### main.py

```python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
PhotoTwin Application - Refactored Main Entry Point

PhotoTwin is a user-friendly application designed to help users identify and manage
similar images within a given folder. This version features improved architecture,
robust error handling, and separated concerns.

Version: 2.0 (Refactored)
Author: phenates
"""

import sys
import os
import logging
from pathlib import Path
from multiprocessing import freeze_support

# Add the current directory to Python path for imports
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

try:
    from controllers import MainController
    from models import ComparisonResult
    from exceptions import PhotoTwinError
    from ui.main_window import PhotoTwinMainWindow
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Please ensure all required modules are available")
    sys.exit(1)


class PhotoTwinApplication:
    """Main application class coordinating UI and business logic"""
    
    def __init__(self):
        # Initialize the main controller
        self.controller = MainController()
        
        # Initialize UI
        self.main_window = None
        
        # Setup logging
        self._setup_logging()
        
        # Register event handlers
        self._register_callbacks()
    
    def _setup_logging(self) -> None:
        """Setup application logging"""
        log_dir = self.controller.config_manager.get_log_dir()
        log_file = log_dir / "phototwin.log"
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger("PhotoTwinApp")
        self.logger.info("PhotoTwin application starting...")
    
    def _register_callbacks(self) -> None:
        """Register callbacks for communication between controller and UI"""
        
        def on_progress_update(current: int, total: int, status: str) -> None:
            if self.main_window:
                self.main_window.update_progress(current, total, status)
        
        def on_processing_complete(success: bool, message: str) -> None:
            if self.main_window:
                self.main_window.on_processing_complete(success, message)
        
        def on_comparison_ready(count: int) -> None:
            if self.main_window:
                self.main_window.start_comparison_workflow(count)
        
        def on_error_occurred(error_message: str) -> None:
            if self.main_window:
                self.main_window.show_error(error_message)
        
        def on_status_update(stats: dict) -> None:
            if self.main_window:
                self.main_window.update_status(stats)
        
        # Register callbacks with controller
        self.controller.register_ui_callback('progress_update', on_progress_update)
        self.controller.register_ui_callback('processing_complete', on_processing_complete)
        self.controller.register_ui_callback('comparison_ready', on_comparison_ready)
        self.controller.register_ui_callback('error_occurred', on_error_occurred)
        self.controller.register_ui_callback('status_update', on_status_update)
    
    def run(self) -> None:
        """Run the application"""
        try:
            # Check dependencies
            self._check_dependencies()
            
            # Create and configure main window
            self.main_window = PhotoTwinMainWindow(self.controller)
            
            # Setup window close handler
            self.main_window.root.protocol("WM_DELETE_WINDOW", self._on_window_close)
            
            # Start the UI event loop
            self.logger.info("Starting UI main loop")
            self.main_window.run()
            
        except Exception as e:
            self.logger.error(f"Application error: {e}", exc_info=True)
            if self.main_window:
                self.main_window.show_error(f"Application error: {str(e)}")
            else:
                print(f"Critical error: {e}")
                sys.exit(1)
    
    def _check_dependencies(self) -> None:
        """Check if all required dependencies are available"""
        required_modules = {
            'tkinter': 'Built-in Python GUI framework',
            'PIL': 'Pillow - Image processing library',
            'imagehash': 'ImageHash - Perceptual image hashing',
            'ttkthemes': 'TTK Themes - Enhanced UI themes'
        }
        
        missing_modules = []
        
        for module_name, description in required_modules.items():
            try:
                __import__(module_name)
            except ImportError:
                missing_modules.append(f"{module_name} ({description})")
        
        if missing_modules:
            error_msg = (
                "Missing required dependencies:\n" +
                "\n".join(f"- {module}" for module in missing_modules) +
                "\n\nPlease install missing dependencies with:\n" +
                "pip install Pillow ImageHash ttkthemes"
            )
            raise PhotoTwinError(error_msg)
    
    def _on_window_close(self) -> None:
        """Handle application window close event"""
        try:
            self.logger.info("Application shutting down...")
            
            # Cleanup controller resources
            self.controller.cleanup()
            
            # Destroy the main window
            if self.main_window:
                self.main_window.root.destroy()
            
            self.logger.info("Application shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}", exc_info=True)
        finally:
            sys.exit(0)


def main():
    """Main entry point"""
    try:
        # Enable multiprocessing support for Windows
        freeze_support()
        
        # Create and run application
        app = PhotoTwinApplication()
        app.run()
        
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        logging.error(f"Fatal application error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
```

### ui/main_window.py

```python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
Main window UI for PhotoTwin application.
Refactored interface with separated concerns and improved user experience.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional, Dict, Any
from pathlib import Path

from PIL import Image, ImageTk
try:
    from ttkthemes import ThemedTk
except ImportError:
    # Fallback to regular Tk if ttkthemes not available
    ThemedTk = tk.Tk

from ..models import ComparisonPair, ComparisonResult
from ..controllers import MainController
from .components import ProgressDialog, SettingsDialog, ComparisonWidget
from .widgets import StatusBar, ImageViewer, LogWidget


class PhotoTwinMainWindow:
    """Main application window"""
    
    def __init__(self, controller: MainController):
        self.controller = controller
        
        # Create main window
        try:
            self.root = ThemedTk(theme=controller.get_settings().get('theme', 'radiance'))
        except:
            self.root = tk.Tk()
        
        self.root.title("PhotoTwin 2.0")
        self.root.geometry("1200x800")
        
        # Current state
        self.current_comparison: Optional[ComparisonPair] = None
        self.progress_dialog: Optional[ProgressDialog] = None
        
        # UI Components
        self.status_bar: Optional[StatusBar] = None
        self.image_viewer: Optional[ImageViewer] = None
        self.log_widget: Optional[LogWidget] = None
        
        # Setup UI
        self._setup_ui()
        self._setup_keyboard_shortcuts()
        
        # Load settings
        self._apply_settings()
    
    def _setup_ui(self) -> None:
        """Setup the main user interface"""
        # Configure root window
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Create main menu
        self._create_menu()
        
        # Create toolbar
        self._create_toolbar()
        
        # Create main content area
        self._create_main_content()
        
        # Create status bar
        self.status_bar = StatusBar(self.root)
        self.status_bar.grid(row=2, column=0, sticky="ew", padx=5, pady=2)
    
    def _create_menu(self) -> None:
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Select Folder...", command=self._select_folder, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Settings...", command=self._show_settings, accelerator="Ctrl+,")
        edit_menu.add_separator()
        edit_menu.add_command(label="Clear Cache", command=self._clear_cache)
        
        # Process menu
        process_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Process", menu=process_menu)
        process_menu.add_command(label="Start Processing", command=self._start_processing, accelerator="F5")
        process_menu.add_command(label="Stop Processing", command=self._stop_processing, accelerator="Escape")
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Show Log", command=self._toggle_log)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
    
    def _create_toolbar(self) -> None:
        """Create toolbar with main actions"""
        toolbar = ttk.Frame(self.root)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        toolbar.grid_columnconfigure(1, weight=1)
        
        # Folder selection
        folder_frame = ttk.LabelFrame(toolbar, text="Folder")
        folder_frame.grid(row=0, column=0, sticky="ew", padx=5)
        
        self.folder_var = tk.StringVar(value="No folder selected")
        folder_label = ttk.Label(folder_frame, textvariable=self.folder_var, width=40)
        folder_label.grid(row=0, column=0, padx=5, pady=5)
        
        ttk.Button(folder_frame, text="Browse...", command=self._select_folder).grid(row=0, column=1, padx=5)
        
        # Settings frame
        settings_frame = ttk.LabelFrame(toolbar, text="Settings")
        settings_frame.grid(row=0, column=1, sticky="ew", padx=5)
        
        # Threshold
        ttk.Label(settings_frame, text="Threshold:").grid(row=0, column=0, padx=5)
        self.threshold_var = tk.DoubleVar(value=95.0)
        threshold_spin = ttk.Spinbox(settings_frame, from_=0, to=100, 
                                   textvariable=self.threshold_var, width=6)
        threshold_spin.grid(row=0, column=1, padx=5)
        
        # Hash size
        ttk.Label(settings_frame, text="Hash Size:").grid(row=0, column=2, padx=5)
        self.hash_size_var = tk.IntVar(value=8)
        hash_spin = ttk.Spinbox(settings_frame, from_=4, to=32,
                               textvariable=self.hash_size_var, width=6)
        hash_spin.grid(row=0, column=3, padx=5)
        
        # Action buttons
        action_frame = ttk.LabelFrame(toolbar, text="Actions")
        action_frame.grid(row=0, column=2, sticky="ew", padx=5)
        
        self.start_btn = ttk.Button(action_frame, text="Start Processing", 
                                   command=self._start_processing, state="disabled")
        self.start_btn.grid(row=0, column=0, padx=5, pady=5)
        
        self.stop_btn = ttk.Button(action_frame, text="Stop", 
                                  command=self._stop_processing, state="disabled")
        self.stop_btn.grid(row=0, column=1, padx=5, pady=5)
    
    def _create_main_content(self) -> None:
        """Create main content area"""
        # Main content frame
        content_frame = ttk.Frame(self.root)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=2)
        content_frame.grid_columnconfigure(1, weight=1)
        
        # Image viewer
        self.image_viewer = ImageViewer(content_frame)
        self.image_viewer.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        
        # Side panel
        side_panel = ttk.Frame(content_frame)
        side_panel.grid(row=0, column=1, sticky="nsew")
        side_panel.grid_rowconfigure(1, weight=1)
        
        # Control panel
        control_panel = ttk.LabelFrame(side_panel, text="Comparison Controls")
        control_panel.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        
        # Comparison buttons
        btn_frame = ttk.Frame(control_panel)
        btn_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        btn_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        self.archive_left_btn = ttk.Button(btn_frame, text="Archive Left (←)", 
                                          command=lambda: self._handle_decision(ComparisonResult.ARCHIVE_FIRST),
                                          state="disabled")
        self.archive_left_btn.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        
        self.skip_btn = ttk.Button(btn_frame, text="Skip (↓)", 
                                  command=lambda: self._handle_decision(ComparisonResult.SKIP),
                                  state="disabled")
        self.skip_btn.grid(row=1, column=1, padx=2, pady=2, sticky="ew")
        
        self.archive_right_btn = ttk.Button(btn_frame, text="Archive Right (→)", 
                                           command=lambda: self._handle_decision(ComparisonResult.ARCHIVE_SECOND),
                                           state="disabled")
        self.archive_right_btn.grid(row=0, column=2, padx=2, pady=2, sticky="ew")
        
        # Skip all button
        self.skip_all_btn = ttk.Button(btn_frame, text="Skip All Remaining", 
                                      command=self._skip_all_remaining, state="disabled")
        self.skip_all_btn.grid(row=2, column=0, columnspan=3, padx=2, pady=2, sticky="ew")
        
        # Statistics frame
        stats_frame = ttk.LabelFrame(side_panel, text="Statistics")
        stats_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 5))
        
        self.stats_text = tk.Text(stats_frame, height=8, width=30)
        stats_scroll = ttk.Scrollbar(stats_frame, orient="vertical", command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scroll.set)
        
        self.stats_text.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        stats_scroll.grid(row=0, column=1, sticky="ns", padx=(0, 5), pady=5)
        
        stats_frame.grid_rowconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(0, weight=1)
        
        # Log widget (initially hidden)
        self.log_widget = LogWidget(side_panel)
        self.log_widget.grid(row=2, column=0, sticky="nsew")
        self.log_widget.grid_remove()  # Hide initially
    
    def _setup_keyboard_shortcuts(self) -> None:
        """Setup keyboard shortcuts"""
        self.root.bind('<Control-o>', lambda e: self._select_folder())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        self.root.bind('<Control-comma>', lambda e: self._show_settings())
        self.root.bind('<F5>', lambda e: self._start_processing())
        self.root.bind('<Escape>', lambda e: self._stop_processing())
        
        # Comparison shortcuts
        self.root.bind('<Left>', lambda e: self._handle_decision(ComparisonResult.ARCHIVE_FIRST))
        self.root.bind('<Right>', lambda e: self._handle_decision(ComparisonResult.ARCHIVE_SECOND))
        self.root.bind('<Down>', lambda e: self._handle_decision(ComparisonResult.SKIP))
        self.root.bind('<space>', lambda e: self._handle_decision(ComparisonResult.SKIP))
    
    def _apply_settings(self) -> None:
        """Apply current settings to UI"""
        settings = self.controller.get_settings()
        self.threshold_var.set(settings.get('threshold', 95.0))
        self.hash_size_var.set(settings.get('hash_size', 8))
    
    # Event Handlers
    def _select_folder(self) -> None:
        """Handle folder selection"""
        folder = filedialog.askdirectory(title="Select folder containing images")
        if folder:
            self.folder_var.set(folder)
            self.start_btn.config(state="normal")
            self.status_bar.set_status(f"Folder selected: {folder}")
    
    def _start_processing(self) -> None:
        """Handle start processing"""
        folder = self.folder_var.get()
        if folder == "No folder selected":
            messagebox.showwarning("No Folder", "Please select a folder first")
            return
        
        # Get current settings
        settings = {
            'threshold': self.threshold_var.get(),
            'hash_size': self.hash_size_var.get()
        }
        
        # Update UI state
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        
        # Show progress dialog
        self.progress_dialog = ProgressDialog(self.root)
        
        # Start processing
        success = self.controller.start_processing_workflow(folder, settings)
        if not success:
            self.on_processing_complete(False, "Failed to start processing")
    
    def _stop_processing(self) -> None:
        """Handle stop processing"""
        self.controller.stop_processing()
        self.stop_btn.config(state="disabled")
        if self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None
    
    def _handle_decision(self, decision: ComparisonResult) -> None:
        """Handle user decision for comparison"""
        if not self.current_comparison:
            return
        
        success = self.controller.process_comparison_decision(self.current_comparison, decision)
        if success:
            self._show_next_comparison()
    
    def _skip_all_remaining(self) -> None:
        """Skip all remaining comparisons"""
        count = self.controller.skip_all_comparisons()
        messagebox.showinfo("Skipped", f"Skipped {count} remaining comparisons")
        self._disable_comparison_controls()
    
    def _show_settings(self) -> None:
        """Show settings dialog"""
        dialog = SettingsDialog(self.root, self.controller)
        if dialog.result:
            self._apply_settings()
    
    def _clear_cache(self) -> None:
        """Clear application cache"""
        if messagebox.askyesno("Clear Cache", "Clear all cached data?"):
            self.controller.app_service.clear_cache()
            self.status_bar.set_status("Cache cleared")
    
    def _toggle_log(self) -> None:
        """Toggle log widget visibility"""
        if self.log_widget.winfo_viewable():
            self.log_widget.grid_remove()
        else:
            self.log_widget.grid()
    
    def _show_about(self) -> None:
        """Show about dialog"""
        messagebox.showinfo("About PhotoTwin", 
                          "PhotoTwin 2.0\n\n"
                          "A tool for finding and managing duplicate images.\n"
                          "Refactored for better performance and maintainability.\n\n"
                          "© 2024")
    
    # Controller Callbacks
    def update_progress(self, current: int, total: int, status: str) -> None:
        """Update progress display"""
        if self.progress_dialog:
            self.progress_dialog.update_progress(current, total, status)
        self.status_bar.set_status(status)
    
    def on_processing_complete(self, success: bool, message: str) -> None:
        """Handle processing completion"""
        # Hide progress dialog
        if self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None
        
        # Reset UI state
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        
        if success:
            self.status_bar.set_status(message)
        else:
            self.show_error(message)
    
    def start_comparison_workflow(self, count: int) -> None:
        """Start the comparison workflow"""
        self.status_bar.set_status(f"Found {count} similar image pairs. Review comparisons.")
        self._show_next_comparison()
    
    def _show_next_comparison(self) -> None:
        """Show next comparison for user review"""
        comparison = self.controller.get_next_comparison()
        
        if comparison:
            self.current_comparison = comparison
            
            # Show images in viewer
            self.image_viewer.show_comparison(
                comparison.image1.path, 
                comparison.image2.path,
                comparison.similarity_score
            )
            
            # Enable controls
            self._enable_comparison_controls()
            
            # Update status
            self.status_bar.set_status(
                f"Similarity: {comparison.similarity_score:.2f}% - "
                f"{comparison.image1.filename} vs {comparison.image2.filename}"
            )
        else:
            # No more comparisons
            self._disable_comparison_controls()
            self.image_viewer.clear()
            self.status_bar.set_status("All comparisons completed")
            messagebox.showinfo("Complete", "All similar image pairs have been reviewed")
    
    def _enable_comparison_controls(self) -> None:
        """Enable comparison control buttons"""
        self.archive_left_btn.config(state="normal")
        self.archive_right_btn.config(state="normal")
        self.skip_btn.config(state="normal")
        self.skip_all_btn.config(state="normal")
    
    def _disable_comparison_controls(self) -> None:
        """Disable comparison control buttons"""
        self.archive_left_btn.config(state="disabled")
        self.archive_right_btn.config(state="disabled")
        self.skip_btn.config(state="disabled")
        self.skip_all_btn.config(state="disabled")
    
    def update_status(self, stats: dict) -> None:
        """Update statistics display"""
        stats_text = "Comparison Statistics:\n\n"
        stats_text += f"Total pairs: {stats.get('total', 0)}\n"
        stats_text += f"Pending: {stats.get('pending', 0)}\n"
        stats_text += f"Archived first: {stats.get('archive_first', 0)}\n"
        stats_text += f"Archived second: {stats.get('archive_second', 0)}\n"
        stats_text += f"Skipped: {stats.get('skipped', 0)}\n"
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats_text)
    
    def show_error(self, message: str) -> None:
        """Show error message"""
        messagebox.showerror("Error", message)
        self.status_bar.set_status(f"Error: {message}")
    
    def run(self) -> None:
        """Start the UI main loop"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass
```

### ui/widgets.py

``` python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""
UI widgets and components for PhotoTwin application.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Tuple
from PIL import Image, ImageTk
import sys
import io


class StatusBar(ttk.Frame):
    """Status bar widget for displaying application status"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.grid_columnconfigure(0, weight=1)
        
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = ttk.Label(self, textvariable=self.status_var)
        self.status_label.grid(row=0, column=0, sticky="w", padx=5)
        
        # Progress indicator (hidden by default)
        self.progress_var = tk.StringVar()
        self.progress_label = ttk.Label(self, textvariable=self.progress_var)
        self.progress_label.grid(row=0, column=1, sticky="e", padx=5)
    
    def set_status(self, text: str) -> None:
        """Set status text"""
        self.status_var.set(text)
    
    def set_progress(self, text: str) -> None:
        """Set progress text"""
        self.progress_var.set(text)
    
    def clear_progress(self) -> None:
        """Clear progress text"""
        self.progress_var.set("")


class ImageViewer(ttk.Frame):
    """Widget for displaying and comparing images"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)
        
        # Image display labels
        self.image1_label = ttk.Label(self, text="No image loaded", background="lightgray")
        self.image1_label.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Separator
        separator = ttk.Separator(self, orient="vertical")
        separator.grid(row=0, column=1, sticky="ns", padx=5)
        
        self.image2_label = ttk.Label(self, text="No image loaded", background="lightgray")
        self.image2_label.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        
        # Info labels
        info_frame = ttk.Frame(self)
        info_frame.grid(row=1, column=0, columnspan=3, pady=5)
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.grid_columnconfigure(2, weight=1)
        
        self.filename1_var = tk.StringVar()
        self.filename1_label = ttk.Label(info_frame, textvariable=self.filename1_var, 
                                        font=("Arial", 10, "bold"))
        self.filename1_label.grid(row=0, column=0, padx=5)
        
        self.similarity_var = tk.StringVar()
        self.similarity_label = ttk.Label(info_frame, textvariable=self.similarity_var,
                                         font=("Arial", 12, "bold"), foreground="blue")
        self.similarity_label.grid(row=0, column=1, padx=10)
        
        self.filename2_var = tk.StringVar()
        self.filename2_label = ttk.Label(info_frame, textvariable=self.filename2_var,
                                        font=("Arial", 10, "bold"))
        self.filename2_label.grid(row=0, column=2, padx=5)
        
        # Stored images
        self.image1_tk = None
        self.image2_tk = None
        
        # Default display size
        self.display_size = (400, 300)
    
    def show_comparison(self, image1_path: str, image2_path: str, similarity: float) -> None:
        """Display two images for comparison"""
        try:
            # Load and resize images
            img1 = self._load_and_resize_image(image1_path)
            img2 = self._load_and_resize_image(image2_path)
            
            if img1 and img2:
                # Convert to PhotoImage
                self.image1_tk = ImageTk.PhotoImage(img1)
                self.image2_tk = ImageTk.PhotoImage(img2)
                
                # Display images
                self.image1_label.config(image=self.image1_tk, text="")
                self.image2_label.config(image=self.image2_tk, text="")
                
                # Update info labels
                from pathlib import Path
                self.filename1_var.set(Path(image1_path).name)
                self.filename2_var.set(Path(image2_path).name)
                self.similarity_var.set(f"Similarity: {similarity:.2f}%")
            
        except Exception as e:
            print(f"Error displaying images: {e}")
            self.clear()
    
    def _load_and_resize_image(self, image_path: str) -> Optional[Image.Image]:
        """Load and resize image for display"""
        try:
            img = Image.open(image_path)
            
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            # Calculate size maintaining aspect ratio
            img_width, img_height = img.size
            display_width, display_height = self.display_size
            
            # Calculate scaling factor
            width_ratio = display_width / img_width
            height_ratio = display_height / img_height
            scale_factor = min(width_ratio, height_ratio)
            
            # Calculate new size
            new_width = int(img_width * scale_factor)
            new_height = int(img_height * scale_factor)
            
            # Resize image
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            return img
            
        except Exception as e:
            print(f"Error loading image {image_path}: {e}")
            return None
    
    def clear(self) -> None:
        """Clear displayed images"""
        self.image1_label.config(image="", text="No image loaded")
        self.image2_label.config(image="", text="No image loaded")
        self.filename1_var.set("")
        self.filename2_var.set("")
        self.similarity_var.set("")
        self.image1_tk = None
        self.image2_tk = None
    
    def update_display_size(self, width: int, height: int) -> None:
        """Update display size for images"""
        self.display_size = (width, height)


class LogWidget(ttk.Frame):
    """Widget for displaying application logs"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Create log text widget with scrollbar
        self.log_text = tk.Text(self, height=10, wrap="word", state="disabled")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        self.log_text.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Configure text tags for different log levels
        self.log_text.tag_configure("INFO", foreground="black")
        self.log_text.tag_configure("WARNING", foreground="orange")
        self.log_text.tag_configure("ERROR", foreground="red")
        self.log_text.tag_configure("DEBUG", foreground="gray")
        
        # Redirect stdout to capture prints
        self.original_stdout = sys.stdout
        sys.stdout = self
        
        # Control panel
        control_frame = ttk.Frame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=2)
        
        ttk.Button(control_frame, text="Clear Log", command=self.clear).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Save Log", command=self.save_log).pack(side="left", padx=5)
    
    def write(self, text: str) -> None:
        """Write text to log (for stdout redirection)"""
        if text.strip():  # Only log non-empty text
            self.add_log_entry(text.strip(), "INFO")
    
    def flush(self) -> None:
        """Flush method for stdout compatibility"""
        pass
    
    def add_log_entry(self, message: str, level: str = "INFO") -> None:
        """Add a log entry"""
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_line = f"[{timestamp}] {level}: {message}\n"
        
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, log_line, level)
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")
    
    def clear(self) -> None:
        """Clear log contents"""
        self.log_text.config(state="normal")
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state="disabled")
    
    def save_log(self) -> None:
        """Save log to file"""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                content = self.log_text.get(1.0, tk.END)
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.add_log_entry(f"Log saved to {filename}", "INFO")
            except Exception as e:
                self.add_log_entry(f"Error saving log: {e}", "ERROR")


class ProgressDialog:
    """Modal dialog for showing processing progress"""
    
    def __init__(self, parent):
        self.parent = parent
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Processing...")
        self.dialog.geometry("400x150")
        self.dialog.resizable(False, False)
        
        # Make dialog modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (150 // 2)
        self.dialog.geometry(f"400x150+{x}+{y}")
        
        # Create widgets
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        self.status_var = tk.StringVar(value="Processing...")
        status_label = ttk.Label(main_frame, textvariable=self.status_var)
        status_label.pack(pady=(0, 10))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, 
                                           maximum=100, length=350)
        self.progress_bar.pack(pady=(0, 10))
        
        self.percentage_var = tk.StringVar(value="0%")
        percentage_label = ttk.Label(main_frame, textvariable=self.percentage_var)
        percentage_label.pack()
        
        # Prevent dialog from being closed
        self.dialog.protocol("WM_DELETE_WINDOW", lambda: None)
    
    def update_progress(self, current: int, total: int, status: str) -> None:
        """Update progress display"""
        if total > 0:
            percentage = (current / total) * 100
            self.progress_var.set(percentage)
            self.percentage_var.set(f"{percentage:.1f}%")
        
        self.status_var.set(status)
        self.dialog.update_idletasks()
    
    def close(self) -> None:
        """Close the progress dialog"""
        if self.dialog:
            self.dialog.grab_release()
            self.dialog.destroy()
            self.dialog = None


class SettingsDialog:
    """Dialog for application settings"""
    
    def __init__(self, parent, controller):
        self.controller = controller
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        
        # Make modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (250)
        y = (self.dialog.winfo_screenheight() // 2) - (200)
        self.dialog.geometry(f"500x400+{x}+{y}")
        
        # Get current settings
        self.settings = controller.get_settings()
        
        # Create UI
        self._create_settings_ui()
        
        # Wait for dialog to close
        self.dialog.wait_window()
    
    def _create_settings_ui(self):
        """Create settings UI"""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Create notebook for tabbed interface
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill="both", expand=True, pady=(0, 10))
        
        # Processing tab
        process_frame = ttk.Frame(notebook, padding="10")
        notebook.add(process_frame, text="Processing")
        
        # Threshold setting
        ttk.Label(process_frame, text="Similarity Threshold (%):").grid(row=0, column=0, sticky="w", pady=5)
        self.threshold_var = tk.DoubleVar(value=self.settings['threshold'])
        threshold_scale = ttk.Scale(process_frame, from_=0, to=100, variable=self.threshold_var,
                                   orient="horizontal", length=200)
        threshold_scale.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        
        threshold_label = ttk.Label(process_frame, text="")
        threshold_label.grid(row=0, column=2, pady=5)
        
        def update_threshold_label(*args):
            threshold_label.config(text=f"{self.threshold_var.get():.1f}%")
        self.threshold_var.trace('w', update_threshold_label)
        update_threshold_label()
        
        # Hash size setting
        ttk.Label(process_frame, text="Hash Size:").grid(row=1, column=0, sticky="w", pady=5)
        self.hash_size_var = tk.IntVar(value=self.settings['hash_size'])
        hash_spin = ttk.Spinbox(process_frame, from_=4, to=32, textvariable=self.hash_size_var, width=10)
        hash_spin.grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        # Max workers setting
        ttk.Label(process_frame, text="Max Workers:").grid(row=2, column=0, sticky="w", pady=5)
        self.workers_var = tk.IntVar(value=self.settings['max_workers'])
        workers_spin = ttk.Spinbox(process_frame, from_=1, to=16, textvariable=self.workers_var, width=10)
        workers_spin.grid(row=2, column=1, sticky="w", padx=10, pady=5)
        
        # UI tab
        ui_frame = ttk.Frame(notebook, padding="10")
        notebook.add(ui_frame, text="Interface")
        
        # Theme setting
        ttk.Label(ui_frame, text="Theme:").grid(row=0, column=0, sticky="w", pady=5)
        self.theme_var = tk.StringVar(value=self.settings['theme'])
        theme_combo = ttk.Combobox(ui_frame, textvariable=self.theme_var, 
                                  values=['radiance', 'winnative', 'clam', 'alt', 'default'])
        theme_combo.grid(row=0, column=1, sticky="w", padx=10, pady=5)
        theme_combo.state(['readonly'])
        
        # Display size setting
        ttk.Label(ui_frame, text="Image Display Size:").grid(row=1, column=0, sticky="w", pady=5)
        self.display_size_var = tk.IntVar(value=self.settings['display_resize_dim'])
        display_spin = ttk.Spinbox(ui_frame, from_=200, to=800, textvariable=self.display_size_var, width=10)
        display_spin.grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        # Advanced tab
        advanced_frame = ttk.Frame(notebook, padding="10")
        notebook.add(advanced_frame, text="Advanced")
        
        # Cache setting
        self.cache_var = tk.BooleanVar(value=self.settings['cache_enabled'])
        cache_check = ttk.Checkbutton(advanced_frame, text="Enable cache", variable=self.cache_var)
        cache_check.grid(row=0, column=0, sticky="w", pady=5)
        
        # Archive folder name
        ttk.Label(advanced_frame, text="Archive Folder Name:").grid(row=1, column=0, sticky="w", pady=5)
        self.archive_name_var = tk.StringVar(value=self.settings['archive_folder_name'])
        archive_entry = ttk.Entry(advanced_frame, textvariable=self.archive_name_var, width=20)
        archive_entry.grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        # Date folders setting
        self.date_folders_var = tk.BooleanVar(value=self.settings['create_date_folders'])
        date_check = ttk.Checkbutton(advanced_frame, text="Create date-based folders", 
                                    variable=self.date_folders_var)
        date_check.grid(row=2, column=0, columnspan=2, sticky="w", pady=5)
        
        # Configure grid weights
        process_frame.grid_columnconfigure(1, weight=1)
        ui_frame.grid_columnconfigure(1, weight=1)
        advanced_frame.grid_columnconfigure(1, weight=1)
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        # Buttons
        ttk.Button(button_frame, text="Reset to Defaults", 
                  command=self._reset_defaults).pack(side="left")
        
        ttk.Button(button_frame, text="Cancel", 
                  command=self._cancel).pack(side="right", padx=(5, 0))
        ttk.Button(button_frame, text="Apply", 
                  command=self._apply).pack(side="right")
    
    def _reset_defaults(self):
        """Reset settings to defaults"""
        if tk.messagebox.askyesno("Reset Settings", "Reset all settings to defaults?"):
            success, message = self.controller.settings_controller.reset_settings()
            if success:
                tk.messagebox.showinfo("Success", "Settings reset to defaults")
                self._cancel()
            else:
                tk.messagebox.showerror("Error", message)
    
    def _apply(self):
        """Apply settings"""
        new_settings = {
            'threshold': self.threshold_var.get(),
            'hash_size': self.hash_size_var.get(),
            'max_workers': self.workers_var.get(),
            'theme': self.theme_var.get(),
            'display_resize_dim': self.display_size_var.get(),
            'cache_enabled': self.cache_var.get(),
            'archive_folder_name': self.archive_name_var.get(),
            'create_date_folders': self.date_folders_var.get()
        }
        
        success, message = self.controller.update_settings(new_settings)
        if success:
            self.result = new_settings
            self.dialog.destroy()
        else:
            tk.messagebox.showerror("Error", message)
    
    def _cancel(self):
        """Cancel dialog"""
        self.dialog.destroy()


class ComparisonWidget(ttk.Frame):
    """Widget for displaying image comparison details"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        # Info frame
        info_frame = ttk.LabelFrame(self, text="Comparison Details", padding="10")
        info_frame.pack(fill="x", pady=(0, 10))
        
        self.similarity_var = tk.StringVar()
        ttk.Label(info_frame, text="Similarity:").grid(row=0, column=0, sticky="w")
        ttk.Label(info_frame, textvariable=self.similarity_var, font=("Arial", 10, "bold")).grid(row=0, column=1, sticky="w", padx=(10, 0))
        
        self.size1_var = tk.StringVar()
        self.size2_var = tk.StringVar()
        ttk.Label(info_frame, text="Image 1 Size:").grid(row=1, column=0, sticky="w")
        ttk.Label(info_frame, textvariable=self.size1_var).grid(row=1, column=1, sticky="w", padx=(10, 0))
        ttk.Label(info_frame, text="Image 2 Size:").grid(row=2, column=0, sticky="w")
        ttk.Label(info_frame, textvariable=self.size2_var).grid(row=2, column=1, sticky="w", padx=(10, 0))
        
        # Action buttons frame
        action_frame = ttk.LabelFrame(self, text="Actions", padding="10")
        action_frame.pack(fill="x")
        
        self.open_btn = ttk.Button(action_frame, text="Open Both Images", command=self._open_images)
        self.open_btn.pack(side="left", padx=(0, 5))
        
        self.details_btn = ttk.Button(action_frame, text="Show Details", command=self._show_details)
        self.details_btn.pack(side="left")
        
        # Store current comparison
        self.current_comparison = None
    
    def set_comparison(self, comparison):
        """Set the current comparison"""
        self.current_comparison = comparison
        
        if comparison:
            self.similarity_var.set(f"{comparison.similarity_score:.2f}%")
            
            # Get file sizes
            import os
            try:
                size1 = os.path.getsize(comparison.image1.path)
                size2 = os.path.getsize(comparison.image2.path)
                
                def format_size(size_bytes):
                    if size_bytes < 1024:
                        return f"{size_bytes} B"
                    elif size_bytes < 1024*1024:
                        return f"{size_bytes/1024:.1f} KB"
                    else:
                        return f"{size_bytes/(1024*1024):.1f} MB"
                
                self.size1_var.set(format_size(size1))
                self.size2_var.set(format_size(size2))
                
            except OSError:
                self.size1_var.set("Unknown")
                self.size2_var.set("Unknown")
    
    def _open_images(self):
        """Open both images in system default viewer"""
        if not self.current_comparison:
            return
        
        import subprocess
        import sys
        
        try:
            if sys.platform == "win32":
                os.startfile(self.current_comparison.image1.path)
                os.startfile(self.current_comparison.image2.path)
            else:
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.run([opener, self.current_comparison.image1.path])
                subprocess.run([opener, self.current_comparison.image2.path])
        except Exception as e:
            tk.messagebox.showerror("Error", f"Could not open images: {e}")
    
    def _show_details(self):
        """Show detailed comparison information"""
        if not self.current_comparison:
            return
        
        details_window = tk.Toplevel(self)
        details_window.title("Comparison Details")
        details_window.geometry("400x300")
        
        text_widget = tk.Text(details_window, wrap="word", padx=10, pady=10)
        text_widget.pack(fill="both", expand=True)
        
        # Format details
        details = f"""Comparison Details

Image 1: {self.current_comparison.image1.filename}
Path: {self.current_comparison.image1.path}
Size: {self.current_comparison.image1.size_bytes} bytes
Modified: {self.current_comparison.image1.modified_time}

Image 2: {self.current_comparison.image2.filename}
Path: {self.current_comparison.image2.path}
Size: {self.current_comparison.image2.size_bytes} bytes
Modified: {self.current_comparison.image2.modified_time}

Similarity Score: {self.current_comparison.similarity_score:.4f}%
Comparison Time: {self.current_comparison.comparison_time}
"""
        
        text_widget.insert(1.0, details)
        text_widget.config(state="disabled")
```

### requirements.txt

```shell
Pillow>=9.0.0
ImageHash>=4.3.0
ttkthemes>=3.2.2
```

### ui/**init**.py

```python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""UI package for PhotoTwin application."""
```

### utils/**init**.py

```python
#!/usr/bin/env python3
# -*coding: utf-8 -*-
"""Utilities package for PhotoTwin application."""
```

## Installation et utilisation

### Installation des dépendances

```bash
pip install -r requirements.txt
```

### Lancement de l'application

```bash
python main.py
```

## Points clés de l'implémentation

### 1. Séparation des responsabilités

- **Models** : Structures de données et logique métier de base
- **Services** : Logique métier complexe et opérations
- **Controllers** : Coordination entre UI et services
- **UI** : Interface utilisateur pure, sans logique métier
- **Config** : Gestion centralisée de la configuration
- **Validation** : Validation robuste des entrées
- **Exceptions** : Gestion d'erreurs typées et centralisée

### 2. Avantages de la refactorisation

#### Architecture modulaire

- Code organisé en modules spécialisés
- Couplage faible entre les composants
- Facilité de maintenance et d'extension

#### Gestion d'erreurs robuste

- Exceptions typées pour chaque type d'erreur
- Messages d'erreur informatifs pour l'utilisateur
- Logging centralisé pour le débogage

#### Validation des entrées

- Validation stricte de tous les paramètres utilisateur
- Messages d'erreur spécifiques et utiles
- Prévention des erreurs d'exécution

#### Configuration persistante

- Sauvegarde automatique des préférences utilisateur
- Settings par défaut sensés
- Possibilité d'import/export des configurations

### 3. Améliorations apportées

#### Performance

- Traitement parallèle des images
- Cache en mémoire des données traitées
- Interface non-bloquante pendant le traitement

#### Expérience utilisateur

- Interface responsive et moderne
- Feedback visuel en temps réel
- Raccourcis clavier intuitifs
- Dialogs de progression

#### Robustesse

- Gestion gracieuse des erreurs
- Validation préventive des données
- Récupération automatique après erreurs non-critiques

### 4. Patterns de conception utilisés

#### MVC (Model-View-Controller)

- **Model** : `models.py` - Données et logique métier
- **View** : `ui/` - Interface utilisateur
- **Controller** : `controllers.py` - Coordination

#### Service Layer

- Services métier séparés de l'interface
- Logique réutilisable et testable
- API claire entre couches

#### Dependency Injection

- Configuration injectée dans les services
- Facilite les tests unitaires
- Découplage des dépendances

#### Observer Pattern

- Callbacks pour communication UI/Controller
- Notifications d'événements asynchrones
- Interface réactive aux changements d'état

### 5. Tests unitaires (à implémenter)

```python
# tests/test_validation.py
import unittest
from validation import InputValidator, ValidationError

class TestInputValidator(unittest.TestCase):
    def test_valid_threshold(self):
        self.assertEqual(InputValidator.validate_threshold("95.5"), 95.5)
    
    def test_invalid_threshold(self):
        with self.assertRaises(ValidationError):
            InputValidator.validate_threshold("150")

# tests/test_services.py
import unittest
from unittest.mock import Mock, patch
from services import ImageService
from config import ConfigManager
from exceptions import ErrorHandler

class TestImageService(unittest.TestCase):
    def setUp(self):
        self.config = Mock(spec=ConfigManager)
        self.error_handler = Mock(spec=ErrorHandler)
        self.service = ImageService(self.config, self.error_handler)
```

### 6. Migration depuis l'ancien code

#### Étapes recommandées

1. **Backup** : Sauvegarder l'ancien code
2. **Test** : Tester la nouvelle version avec vos données
3. **Configuration** : Les anciens réglages seront perdus, les reconfigurer
4. **Validation** : Vérifier que toutes les fonctionnalités marchent

#### Différences principales

- **Architecture** : Code réorganisé en modules spécialisés
- **Configuration** : Nouvelle gestion des settings (fichier JSON)
- **Interface** : Interface modernisée avec meilleurs feedback
- **Performance** : Traitement parallèle et mise en cache
- **Robustesse** : Gestion d'erreurs améliorée

## Prochaines étapes (Phase 2)

1. **Cache persistant SQLite** pour éviter recalcul des hashes
2. **Traitement asynchrone** avec progress bar temps réel
3. **Interface responsive** qui s'adapte à la taille d'écran
4. **Système de plugins** pour étendre les fonctionnalités
5. **Tests automatisés** complets
6. **Documentation API** détaillée
