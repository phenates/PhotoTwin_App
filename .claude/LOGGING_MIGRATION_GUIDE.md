# 📋 Guide de Migration - Système de Logging Unifié

## 🎯 Objectif

Remplacer progressivement les appels à `print()`, `logger.*`, et `Messagebox.*` par le système unifié `AppNotifier`.

## 📊 Avantages du nouveau système

✅ **Un seul point d'entrée** - Plus besoin de choisir entre print/logger/messagebox
✅ **Routage intelligent** - Le message va automatiquement aux bons endroits (fichier, UI, dialog)
✅ **Configuration centralisée** - Tout dans `constants.py`
✅ **Toast notifications** - Notifications non-bloquantes pour erreurs mineures
✅ **Thread-safe** - Gestion automatique des mises à jour UI
✅ **Niveau SUCCESS** - Pour célébrer les opérations réussies (affiché en vert)

## 🔄 Tableau de Correspondance

### Avant → Après

| Ancien code | Nouveau code | Résultat |
|-------------|--------------|----------|
| `print("Message")` | `notifier.info("Message")` | Fichier log + UI widget |
| `logger.debug("Debug")` | `notifier.debug("Debug")` | Fichier log uniquement |
| `logger.info("Info")` | `notifier.info("Info")` | Fichier log + UI widget |
| `logger.warning("Warning")` | `notifier.warning("Warning")` | Fichier log + UI widget + Toast |
| `logger.error("Error")` | `notifier.error("Error")` | Fichier log + UI widget + Toast |
| `Messagebox.show_error("Error", "Title")` | `notifier.error("Error", show_dialog=True)` | + Dialog bloquant |
| `Messagebox.show_warning("Warn", "Title")` | `notifier.warning("Warn", show_dialog=True)` | + Dialog bloquant |
| `Messagebox.show_info("Info", "Title")` | `notifier.info("Info", show_dialog=True)` | + Dialog bloquant |
| N/A | `notifier.success("Done!")` | Fichier log + UI widget (vert) |

## 📝 Exemples de Migration

### Exemple 1 : Simple print() → notifier

**AVANT** :
```python
print("Background comparison worker started")
```

**APRÈS** :
```python
notifier.info("Background comparison worker started")
```

**Effet** : Message écrit dans le fichier log ET affiché dans le widget UI

---

### Exemple 2 : Logger avec exception → notifier

**AVANT** :
```python
try:
    # code...
except Exception as e:
    logger.error(f"Error saving preferences: {e}", exc_info=True)
```

**APRÈS** :
```python
try:
    # code...
except Exception as e:
    notifier.error("Error saving preferences", exception=e)
```

**Effet** : Erreur loggée avec traceback complet + Toast notification

---

### Exemple 3 : Messagebox bloquant → notifier

**AVANT** :
```python
Messagebox.show_error(
    "The following libraries are missing: {libs}",
    "Missing Libraries"
)
```

**APRÈS** :
```python
notifier.critical(
    f"The following libraries are missing: {libs}",
    show_dialog=True
)
```

**Effet** : Erreur critique loggée + Dialog bloquant (configuré par défaut pour CRITICAL)

---

### Exemple 4 : Print avec condition → notifier

**AVANT** :
```python
print(
    f"Comparing {filename} with {existing_filename}: "
    f"Similarity Score = {similarity_score:.2f}%"
)
```

**APRÈS** :
```python
notifier.debug(
    f"Comparing {filename} with {existing_filename}: "
    f"Similarity Score = {similarity_score:.2f}%"
)
```

**Effet** : Écrit dans le fichier log uniquement (pas dans l'UI pour éviter le spam)

---

### Exemple 5 : Succès d'opération → notifier.success()

**AVANT** :
```python
# Pas de message de succès dans l'ancien système
self.ui_manager.status_label.config(text="Similarity search completed.")
```

**APRÈS** :
```python
notifier.success("Similarity search completed")
self.ui_manager.status_label.config(text="Similarity search completed.")
```

**Effet** : Message de succès en VERT dans l'UI + fichier log

---

### Exemple 6 : Méthodes de commodité

**AVANT** :
```python
print("Starting image comparison...")
# ... processing ...
print("Image comparison completed successfully")
```

**APRÈS** :
```python
notifier.operation_started("Image comparison")
# ... processing ...
notifier.operation_completed("Image comparison")
```

**Effet** : Messages cohérents avec formatage uniforme

---

## 🎨 Méthodes de Commodité Disponibles

### Opérations
```python
notifier.operation_started("Hashing images")
notifier.operation_completed("Hashing images")
notifier.operation_failed("Hashing images", "File not found")
```

### Progression
```python
notifier.progress(current=5, total=10, item="images")
# Output: "Processing images: 5/10 (50.0%)"
```

### Opérations fichier
```python
notifier.file_operation("Saved", "/path/to/file.jpg", success=True)
notifier.file_operation("Opened", "/path/to/file.jpg", success=False)
```

---

## 📂 Fichiers à Migrer (Priorité)

### Haute priorité (beaucoup d'occurrences)
1. ✅ `src/main.py` - Déjà partiellement migré (notifier importé)
2. `src/ui/main_window.py` - 3 occurrences de print()
3. `src/core/image_comparison_worker.py` - 4 occurrences de print()
4. `src/utils/error_handler.py` - Peut être déprécié

### Moyenne priorité
5. `src/core/image_processor.py` - 2 occurrences de print()

### Basse priorité (scripts/tests)
6. `scripts/bump_version.py`
7. `tests/benchmark/benchmark_hash.py`

---

## ⚙️ Configuration

Toutes les options sont dans `src/config/constants.py` :

### Niveaux de log
```python
DEFAULT_LOG_LEVEL = LOG_LEVEL_INFO  # DEBUG | INFO | WARNING | ERROR | CRITICAL
```

### Activer/Désactiver les canaux
```python
LOG_FILE_ENABLED = True          # Logging dans fichier
UI_LOG_ENABLED = True            # Affichage dans widget UI
TOAST_ENABLED = True             # Notifications toast
```

### Dialogs automatiques
```python
DIALOG_AUTO_SHOW_WARNING = False  # Ne pas bloquer pour warnings
DIALOG_AUTO_SHOW_ERROR = False    # Toast au lieu de dialog
DIALOG_AUTO_SHOW_CRITICAL = True  # Toujours bloquer pour critical
```

### Toast
```python
TOAST_DURATION_MS = 3000          # 3 secondes
TOAST_POSITION = 'bottom-right'   # top-left | top-right | bottom-left | bottom-right
```

---

## 🚀 Migration Progressive - Plan d'Action

### Phase 1 : Infrastructure (✅ FAIT)
- [x] Créer `app_notifier.py`
- [x] Ajouter configuration dans `constants.py`
- [x] Intégrer avec UI widget dans `main.py`

### Phase 2 : Migration des fichiers critiques (EN COURS)
- [ ] Migrer `src/main.py` (fichier principal)
- [ ] Migrer `src/ui/main_window.py` (UI)
- [ ] Migrer `src/core/image_comparison_worker.py` (worker thread)

### Phase 3 : Migration complète
- [ ] Migrer tous les autres fichiers
- [ ] Supprimer les imports inutilisés (print redirigé, Messagebox direct)
- [ ] Tester toutes les fonctionnalités

### Phase 4 : Nettoyage
- [ ] Optionnel : Déprécier `src/utils/error_handler.py` si non utilisé ailleurs
- [ ] Mettre à jour la documentation

---

## 🧪 Test de Validation

Pour tester le nouveau système :

```python
from src.utils.app_notifier import notifier

# Tester tous les niveaux
notifier.debug("Debug message (file only)")
notifier.info("Info message (file + UI)")
notifier.success("Success message (file + UI in green)")
notifier.warning("Warning message (file + UI + toast)")
notifier.error("Error message (file + UI + toast)")
notifier.critical("Critical error (file + UI + dialog)")

# Tester les méthodes de commodité
notifier.operation_started("Test operation")
notifier.progress(5, 10)
notifier.operation_completed("Test operation")
```

---

## ❓ FAQ

**Q: Dois-je tout migrer d'un coup ?**
R: Non ! Migration progressive recommandée. Commencez par les fichiers principaux.

**Q: Les anciens print() vont casser le code ?**
R: Non, ils continueront de fonctionner, mais n'utiliseront pas le système unifié.

**Q: Comment désactiver temporairement les toasts ?**
R: Dans `constants.py`, mettez `TOAST_ENABLED = False`

**Q: Comment voir plus de détails dans les logs ?**
R: Dans `constants.py`, mettez `DEFAULT_LOG_LEVEL = LOG_LEVEL_DEBUG`

**Q: Les dialogs bloquent trop l'UI ?**
R: Ajustez `DIALOG_AUTO_SHOW_*` dans `constants.py`

---

## 📞 Support

En cas de problème avec le nouveau système, consultez :
- Ce guide
- Code source : `src/utils/app_notifier.py`
- Configuration : `src/config/constants.py`
