# Instructions de Workflow pour PhotoTwin

Ce fichier contient les préférences de workflow et les instructions à suivre lors du développement de PhotoTwin.

## 📋 Workflow Standard (Optimisé pour économie de tokens)

### Après chaque étape majeure (Point TODO)

1. **Implémenter les changements**
   - Suivre les bonnes pratiques de code
   - Respecter l'architecture modulaire établie
   - Ajouter des docstrings complètes

2. **Tester l'implémentation**
   - Vérifier que l'application démarre
   - Tester les nouvelles fonctionnalités
   - S'assurer qu'aucune régression n'a été introduite

3. **Demander au dev de tester l'implémentation**
   - Vérifier que l'application démarre
   - Tester les nouvelles fonctionnalités
   - S'assurer qu'aucune régression n'a été introduite

4. **Préparer la documentation**
   - Mettre à jour `.claude/STATUS.md` :
     - Ajouter une nouvelle entrée dans "Historique des Modifications Récentes"
     - Format : Date, Titre, Message de commit (sans hash), Branche
     - Exemple : `- **Commit :** test: Add comprehensive unit tests with 79% coverage`
     - Détailler les tâches réalisées, résultat, temps, impact
   - Si applicable : Mettre à jour `ANALYSIS_COMPLETE.md` (marquer TODO comme complété ✅)

5. **⚡ NOUVEAU : Suggérer commit au dev (économie de tokens)**
   - **NE PAS créer de commit automatiquement**
   - **Fournir au développeur :**
     - ✅ **Message de commit suggéré** (format conventionnel)
     - ✅ **Liste des fichiers à stager**
     - ✅ **Recommandation de version bump** (si applicable)
       - Type : MAJOR, MINOR, ou PATCH
       - Justification du type de bump
       - Contenu suggéré pour `src/version.py`
       - Contenu suggéré pour `CHANGELOG.md`
   - Le développeur effectuera lui-même :
     - `git add` des fichiers
     - `git commit` avec le message suggéré
     - Version bump (si recommandé)
     - Création du tag git
   - **Avantage** : Économie de ~1500-2500 tokens par point TODO

### Format de la suggestion au développeur

```markdown
## 📝 Prêt pour commit

### Fichiers à commiter
```bash
git add src/file1.py src/file2.py .claude/STATUS.md
```

### Message de commit suggéré
```
type: Short description

Detailed explanation of what changed and why.

- Change 1
- Change 2
- Change 3
```

### 📦 Recommandation de version bump

**Type** : MINOR (v1.3.0 → v1.4.0)

**Justification** : Nouvelle fonctionnalité (error handling) backward compatible

**À faire** :
1. Éditer `src/version.py` :
   - `__version__ = "1.4.0"`
   - `__version_info__ = (1, 4, 0)`
   - Ajouter à VERSION_HISTORY : `"1.4.0": "feat: Add error handling"`

2. Éditer `CHANGELOG.md` : Ajouter section [1.4.0] avec :
   - ### Added
   - ### Changed
   - ### Benefits

3. Mettre à jour `.claude/STATUS.md` : Version actuelle → v1.4.0

4. Créer commit de version bump :
```bash
git add src/version.py CHANGELOG.md .claude/STATUS.md
git commit -m "chore: Bump version to v1.4.0"
```

5. Créer tag :
```bash
git tag -a v1.4.0 -m "Version 1.4.0 - Error handling"
```
```

## 🎯 Format des Commits

### Structure
```
type: Short description (imperative mood)

Detailed explanation of what changed and why.
Can be multiple paragraphs.

- Bullet points for specific changes
- Another change
- Yet another change
```

### Types de commit
- **feat**: Nouvelle fonctionnalité
- **fix**: Correction de bug
- **refactor**: Refactorisation sans changement de fonctionnalité
- **docs**: Documentation uniquement
- **chore**: Tâches de maintenance (version, build, etc.)
- **test**: Ajout ou modification de tests
- **perf**: Amélioration de performance
- **style**: Changements de formatage (sans impact sur le code)

### Exemples
```bash
# Nouvelle fonctionnalité
feat: Implement non-blocking UI with threading

Added ImageComparisonWorker thread for background processing.
UI remains responsive during long operations.

- Created worker thread with pause/resume/stop
- Added thread-safe callbacks for UI updates
- Integrated stop button for user control

# Correction de bug
fix: Resolve Skip button workflow issue

Skip button now continues to next pair instead of stopping.
Changed result flag from False to True when skipping.

- Updated set_archive_choice() logic
- Fixed worker termination handling

# Refactoring
refactor: Decompose complex functions into smaller methods

Split find_and_move_process() (86 lines) into 10 focused methods.
Reduced cyclomatic complexity from ~15 to <5 per method.

- _validate_inputs()
- _get_image_paths()
- _calculate_hashes()
- etc.
```

## 🔄 Gestion des Versions

### Quand bumper la version

- **PATCH (x.x.X)** :
  - Corrections de bugs
  - Petites améliorations
  - Documentation

- **MINOR (x.X.0)** :
  - Nouvelles fonctionnalités
  - Refactoring significatif
  - Améliorations UX importantes
  - Nouveaux modules/classes

- **MAJOR (X.0.0)** :
  - Changements d'architecture majeurs
  - Breaking changes
  - Nouvelles fonctionnalités changeant le scope

### Exemples de décision de bump

| Changement               | Type        | Exemple          |
| ------------------------ | ----------- | ---------------- |
| Fix bouton Skip          | PATCH       | v1.2.1 → v1.2.2  |
| Threading UI             | MINOR       | v1.2.0 → v1.3.0  |
| Exceptions + Logging     | MINOR       | v1.3.0 → v1.4.0  |
| Tests unitaires          | PATCH/MINOR | Selon couverture |
| Réorganisation structure | MINOR       | v1.2.0 → v1.3.0  |
| MVC refactor             | MAJOR       | v1.0.0 → v2.0.0  |

## 📂 Structure des Branches

### Branche actuelle
- **`refactoring`** : Refactoring et amélioration du code existant

### Stratégie de branches
- `main` / `master` : Code stable, production-ready
- `refactoring` : Améliorations de l'architecture et du code
- `feature/[nom]` : Nouvelles fonctionnalités spécifiques
- `fix/[nom]` : Corrections de bugs spécifiques

## 🧪 Tests

### Avant chaque commit
1. Vérifier que l'application démarre : `python -m src.main`
2. Tester les fonctionnalités modifiées
3. S'assurer qu'aucune erreur n'apparaît dans la console

### Pour les changements majeurs
1. Tester avec plusieurs dossiers d'images
2. Tester les cas limites (dossier vide, 1 image, etc.)
3. Vérifier la gestion des erreurs

### Tests unitaires
```bash
# Lancer tous les tests
python -m pytest tests/unit/ -v

# Avec coverage
python -m pytest tests/unit/ -v --cov=src --cov-report=term-missing
```

## 📖 Documentation

### Docstrings obligatoires pour
- Toutes les classes
- Toutes les méthodes publiques
- Toutes les fonctions

### Format Google Style
```python
def method_name(param1: str, param2: int) -> bool:
    """
    Short description.

    Longer description if needed.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ExceptionType: When this exception is raised
    """
```

## 🎨 Style de Code

### Suivre PEP 8
- Lignes max 79-88 caractères (flexible pour lisibilité)
- Imports organisés (stdlib, third-party, local)
- 2 lignes blanches entre les classes
- 1 ligne blanche entre les méthodes

### Nommage
- Classes : `PascalCase`
- Fonctions/méthodes : `snake_case`
- Constantes : `UPPER_SNAKE_CASE`
- Privé : `_leading_underscore`

## 🚀 Priorités

### Ordre de traitement des TODO
Suivre l'ordre défini dans ANALYSIS_COMPLETE.md, section "TODO LIST PRIORITAIRE" :

1. 🔴 CRITIQUE (À faire en premier)
2. 🟡 IMPORTANT (Après critiques)
3. 🔵 MOYEN (Amélioration)
4. 💚 BONUS (Optionnel)

## 📝 Format des entrées STATUS.md

### Template pour nouvelle entrée

```markdown
### ✅ [DATE] - [TITRE DU POINT]
- **Commit :** [Message du commit]
- **Branche :** `[nom_branche]`
- **Tâches réalisées :**
  - ✅ [Tâche 1]
    - [Sous-tâche 1]
    - [Sous-tâche 2]
  - ✅ [Tâche 2]
  - ✅ [Tâche 3]
- **Résultat :** [Description du résultat]
- **Temps :** ~[X] heures (estimation initiale : [Y] heures)
- **Impact :** ⭐⭐⭐⭐⭐ [Description de l'impact]
```

### Notation Impact
- ⭐⭐⭐⭐⭐ : Critique, transformationnel
- ⭐⭐⭐⭐☆ : Très important
- ⭐⭐⭐☆☆ : Important
- ⭐⭐☆☆☆ : Utile
- ⭐☆☆☆☆ : Mineur

## 💡 Rappels Importants

- ✅ Toujours mettre à jour `.claude/STATUS.md` après chaque point complété
- ✅ Commits en anglais, messages descriptifs
- ✅ **NOUVEAU** : Suggérer commits au lieu de les créer (économie tokens)
- ✅ Tester avant de commit
- ✅ Documenter le temps réel vs estimation
- ✅ Garder la branche `refactoring` à jour
- ✅ Créer des tags git pour les versions importantes
- ✅ Marquer les TODO comme ✅ dans `ANALYSIS_COMPLETE.md`

---

**Dernière mise à jour :** 15 Janvier 2025
**Version du workflow :** 2.0 (Optimisé tokens)
