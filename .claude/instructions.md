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

4. **Proposer un bump de version**
   - Suivant le type de changement, proposer un bump de version adéquat (MAJOR, MINOR, PATCH)
   - Attendre validation de l'utilisateur avant de procéder

5. **Préparer la documentation AVANT le commit**
   - ⚠️ **IMPORTANT** : Mettre à jour TOUTE la documentation AVANT de créer le commit
   - Mettre à jour `.claude/STATUS.md` :
     - Ajouter une nouvelle entrée dans "Historique des Modifications Récentes"
     - Format : Date, Titre, Message de commit (sans hash), Branche
     - Exemple : `- **Commit :** test: Add comprehensive unit tests with 79% coverage`
     - Détailler les tâches réalisées, résultat, temps, impact
   - Si bump de version : Mettre à jour `src/version.py` et `CHANGELOG.md`
   - Marquer la TODO correspondante comme complétée avec ✅ dans CLAUDE.md si applicable

6. **Créer UN SEUL commit atomique**
   - ⚠️ **RÈGLE CRITIQUE** : UN SEUL commit qui inclut code + documentation + version
   - Le commit doit inclure :
     - Tous les fichiers de code modifiés
     - `.claude/STATUS.md` mis à jour (avec message de commit mais sans hash)
     - `CLAUDE.md` si modifié
     - `src/version.py` et `CHANGELOG.md` si bump de version
   - Message en **anglais**
   - Format : `type: description`
   - Types : feat, fix, refactor, docs, chore, test, perf
   - Description détaillée dans le corps du commit
   - **IMPORTANT** : Pas de référence à Claude Code comme auteur
   - **IMPORTANT** : Ne jamais commiter automatiquement, toujours demander à l'utilisateur de valider le commit

7. **Après le commit**
   - Si bump de version : Créer le tag git (ex: `v1.2.3`)
   - ⚠️ **Plus besoin de deuxième commit** : Le hash n'est plus inclus dans STATUS.md 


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

## 🔄 Exemple de Workflow Complet

### Scénario : Fix d'un bug avec bump de version PATCH

```bash
# 1. Implémenter le fix dans le code
# (modifier src/main.py, src/ui/main_window.py, etc.)

# 2. Tester l'application
# python -m src.main

# 3. Demander au dev de tester
# (attendre confirmation)

# 4. Proposer bump de version
# "Je propose un bump PATCH (v1.2.2 → v1.2.3) pour ce bugfix. D'accord ?"

# 5. Préparer TOUTE la documentation AVANT le commit
# - Modifier .claude/STATUS.md (ajouter entrée avec hash "TBD")
# - Modifier src/version.py (1.2.3)
# - Modifier CHANGELOG.md (ajouter section [1.2.3])

# 6. Créer UN SEUL commit atomique
git add src/main.py src/ui/main_window.py .claude/STATUS.md src/version.py CHANGELOG.md
git commit -m "fix: Resolve issue with image loading timeout

Fixed bug where large images would timeout during loading.
Increased timeout from 5s to 30s and added retry logic.

Version bumped from v1.2.2 to v1.2.3 (PATCH)

Files changed:
- src/main.py: Increase timeout value
- src/ui/main_window.py: Add retry logic
- .claude/STATUS.md: Document fix
- src/version.py: Bump to v1.2.3
- CHANGELOG.md: Add v1.2.3 entry"

# 7. Après le commit
# - Récupérer le hash : abc1234
# - Modifier .claude/STATUS.md : remplacer "TBD" par "abc1234"
git add .claude/STATUS.md
git commit -m "docs: Update commit hash in STATUS.md"

# - Créer le tag
git tag -a v1.2.3 -m "Version 1.2.3 - Fix image loading timeout"
```

### ❌ ANCIEN workflow (À NE PLUS FAIRE)
```bash
# ❌ Commit 1 : Code seulement
git commit -m "fix: Resolve issue with image loading"

# ❌ Commit 2 : Documentation séparée
git commit -m "docs: Update STATUS.md with fix details"

# ❌ Commit 3 : Version bump séparé
git commit -m "chore: Bump version to v1.2.3"
```

### ✅ NOUVEAU workflow (À FAIRE)
```bash
# ✅ UN SEUL commit atomique incluant tout
git commit -m "fix: Resolve issue with image loading timeout

[...détails...]

Version bumped from v1.2.2 to v1.2.3 (PATCH)

Files changed:
- src/main.py
- .claude/STATUS.md
- src/version.py
- CHANGELOG.md"

# ✅ Puis un petit commit pour mettre à jour le hash
git commit -m "docs: Update commit hash in STATUS.md"

# ✅ Et le tag
git tag -a v1.2.3 -m "Version 1.2.3"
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
