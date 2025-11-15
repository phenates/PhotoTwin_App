# Instructions de Workflow pour PhotoTwin

Ce fichier contient les préférences de workflow et les instructions à suivre lors du développement de PhotoTwin.

## 📋 Workflow Standard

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

4. **Mettre à jour CLAUDE.md**
   - Section "Historique des Modifications"
   - Ajouter une nouvelle entrée avec :
     - Date
     - Titre du point complété
     - Commit hash
     - Branche
     - Tâches réalisées (détaillées)
     - Résultat
     - Temps réel vs estimation
     - Impact (notation étoiles)
   - Marquer la TODO correspondante comme complétée avec ✅

5. **Proposer un bump de version**
   - Suivant le type proposer un bump de version adéquate

6. **Créer un commit Git**
   - Message en **anglais**
   - Format : `type: description`
   - Types : feat, fix, refactor, docs, chore, test
   - Description détaillée dans le corps du commit
   - **IMPORTANT** : Pas de référence à Claude Code comme auteur
   - **IMPORTANT** : Ne jamais commiter automatiquement, toujours demander a l'utilisateur de valider le commit. 


## 🎯 Format des Commits

### Structure
```
type: Short description (imperative mood)

Detailed explanation of what changed and why.
Can be multiple paragraphs.

- Bullet points for specific changes
- Another change
- Yet another change

Files changed:
- path/to/file1.py
- path/to/file2.py
```

### Types de commit
- **feat**: Nouvelle fonctionnalité
- **fix**: Correction de bug
- **refactor**: Refactorisation sans changement de fonctionnalité
- **docs**: Documentation uniquement
- **chore**: Tâches de maintenance (version, build, etc.)
- **test**: Ajout ou modification de tests
- **style**: Changements de formatage (sans impact sur le code)

### Exemples
```bash
# Nouvelle fonctionnalité
feat: Implement non-blocking UI with threading

Added background worker thread for image comparison...

# Correction de bug
fix: Resolve memory leak in image hash cache

Fixed issue where image hashes were not properly cleared...

# Refactoring
refactor: Decompose complex functions into smaller methods

Split find_and_move_process() into 10 focused methods...
```

## 📝 Format des entrées CLAUDE.md

### Template pour nouvelle entrée

```markdown
### ✅ [DATE] - [TITRE DU POINT]
- **Commit :** `[HASH]` - [Message du commit]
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

## 🔄 Gestion des Versions

### Quand bumper la version

Utiliser `bump_version.py` après avoir complété un ou plusieurs points TODO significatifs :

```bash
# Pour un point TODO CRITIQUE ou IMPORTANT
python bump_version.py minor "Add: description du changement"

# Pour corrections de bugs ou améliorations mineures
python bump_version.py patch "Fix: description de la correction"

# Pour changements majeurs incompatibles
python bump_version.py major "Breaking: description du changement"
```

### Stratégie de versioning pour PhotoTwin

- **PATCH (x.x.X)** :
  - Corrections de bugs
  - Petites améliorations
  - Documentation

- **MINOR (x.X.0)** :
  - Nouvelles fonctionnalités
  - Refactoring significatif
  - Améliorations UX importantes

- **MAJOR (X.0.0)** :
  - Changements d'architecture majeurs
  - Breaking changes
  - Nouvelles fonctionnalités changeant le scope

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
Suivre l'ordre défini dans CLAUDE.md, section "TODO LIST PRIORITAIRE" :

1. 🔴 CRITIQUE (À faire en premier)
2. 🟡 IMPORTANT (Après critiques)
3. 🔵 MOYEN (Amélioration)
4. 💚 BONUS (Optionnel)

## 💡 Rappels Importants

- ✅ Toujours mettre à jour CLAUDE.md après chaque point complété
- ✅ Commits en anglais, messages descriptifs
- ✅ Pas de référence à "Claude Code" comme auteur
- ✅ Tester avant de commit
- ✅ Documenter le temps réel vs estimation
- ✅ Garder la branche `refactoring` à jour
- ✅ Créer des tags git pour les versions importantes

---

**Dernière mise à jour :** 14 Janvier 2025
**Version du workflow :** 1.0
