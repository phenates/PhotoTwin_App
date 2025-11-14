# 📋 Résumé Rapide du Workflow

## 🔄 Cycle de Développement

```
┌─────────────────────────────────────────────────────────────┐
│  1. Sélectionner un Point TODO (ordre de priorité)         │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  2. Implémenter les changements                             │
│     - Code propre et documenté                              │
│     - Tests au fur et à mesure                              │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  3. Tester l'application                                    │
│     ✓ Lancement: python -m src.main                         │
│     ✓ Fonctionnalités modifiées                             │
│     ✓ Pas de régressions                                    │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  4. Git Commit (EN ANGLAIS)                                 │
│     git add [fichiers]                                      │
│     git commit -m "type: description                        │
│                                                              │
│     Detailed explanation...                                 │
│     - Change 1                                               │
│     - Change 2"                                              │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  5. Mettre à jour CLAUDE.md                                 │
│     - Ajouter entrée dans "Historique des Modifications"   │
│     - Marquer TODO comme ✅ COMPLÉTÉ                        │
│     - Documenter temps réel vs estimation                   │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  6. Commit CLAUDE.md                                        │
│     git add CLAUDE.md                                       │
│     git commit -m "docs: Update CLAUDE.md with Point #X"   │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
          [Recommencer]
```

## ⚡ Commandes Rapides

### Démarrer un nouveau point
```bash
# 1. Vérifier l'état
git status

# 2. Implémenter...
# (coder, tester)

# 3. Tester
python -m src.main
```

### Commit standard
```bash
# 1. Stage les fichiers
git add src/...

# 2. Commit avec message détaillé
git commit -m "feat: Short description

Detailed explanation of changes.

- Specific change 1
- Specific change 2

Files changed:
- src/file1.py
- src/file2.py"

# 3. Update CLAUDE.md
# (éditer manuellement ou via script)

# 4. Commit CLAUDE.md
git add CLAUDE.md
git commit -m "docs: Update CLAUDE.md with Point #X completion"
```

## 📊 Template Commit Message

```
type: Description courte (50 chars max)

Explication détaillée de ce qui a changé et pourquoi.
Plusieurs paragraphes si nécessaire.

Changements spécifiques:
- Premier changement
- Deuxième changement
- Troisième changement

Fichiers modifiés:
- chemin/vers/fichier1.py
- chemin/vers/fichier2.py

Impact: Description de l'impact (UX, performance, etc.)
```

### Types de commits
- `feat:` Nouvelle fonctionnalité
- `fix:` Correction de bug
- `refactor:` Refactorisation
- `docs:` Documentation
- `chore:` Maintenance
- `test:` Tests

## 📝 Template CLAUDE.md

```markdown
### ✅ DD Janvier 2025 - Titre du Point (#X)
- **Commit :** `abc1234` - Message du commit
- **Branche :** `refactoring`
- **Tâches réalisées :**
  - ✅ Tâche principale 1
    - Sous-tâche 1
    - Sous-tâche 2
  - ✅ Tâche principale 2
  - ✅ Tâche principale 3
- **Résultat :** Description du résultat obtenu
- **Temps :** ~X heures (estimation initiale : Y heures)
- **Impact :** ⭐⭐⭐⭐⭐ Description de l'impact
```

## 🎯 Checklist Avant Commit

- [ ] Code testé et fonctionnel
- [ ] Application démarre sans erreur
- [ ] Docstrings ajoutées/mises à jour
- [ ] Pas de code commenté inutile
- [ ] Message de commit en anglais
- [ ] Pas de référence à "Claude Code"
- [ ] CLAUDE.md sera mis à jour après

## 🚀 Bump Version (après plusieurs points)

```bash
# Pour nouvelles fonctionnalités
python bump_version.py minor "Add: description"

# Pour corrections
python bump_version.py patch "Fix: description"

# Le script met à jour automatiquement:
# - src/version.py
# - CHANGELOG.md
# - Crée un tag git
```

---

**💡 Astuce :** Gardez ce fichier ouvert pendant le développement pour référence rapide !
