# Dead Code Detection Script

Script pour détecter le code mort (fonctions, méthodes, classes non utilisées) dans la base de code PhotoTwin.

## Installation

Le script installe automatiquement la bibliothèque `vulture` si elle n'est pas présente.

## Utilisation

### Analyse basique (confiance 60%)
```bash
python scripts/find_dead_code.py
```

### Analyse avec confiance personnalisée
```bash
python scripts/find_dead_code.py --min-confidence 70
```

### Générer un rapport
```bash
python scripts/find_dead_code.py --min-confidence 60 --report dead_code_report.md
```

## Paramètres

- `--min-confidence`: Niveau de confiance minimum (0-100, défaut: 60)
  - **70-100**: Très peu de faux positifs, code mort évident
  - **60-70**: Bon équilibre entre précision et rappel (recommandé)
  - **30-60**: Plus de résultats mais plus de faux positifs
  - **0-30**: Très agressif, beaucoup de faux positifs

- `--report`: Sauvegarder le rapport dans un fichier Markdown

## Résultats de l'analyse PhotoTwin

### ✅ État actuel (Janvier 2025)

**Aucun code mort détecté** à tous les niveaux de confiance (30%, 60%, 70%)!

Cela signifie que:
- ✅ Toutes les fonctions sont utilisées
- ✅ Toutes les méthodes sont appelées
- ✅ Toutes les classes sont instanciées
- ✅ Tous les imports sont nécessaires
- ✅ La refactorisation a été bien faite

## Interprétation des résultats

Le script catégorise le code mort en:
- **[CLASS]**: Classes non instanciées
- **[FUNC]**: Fonctions non appelées
- **[METHOD]**: Méthodes non utilisées
- **[PROP]**: Propriétés non accédées
- **[ATTR]**: Attributs non référencés
- **[VAR]**: Variables non lues
- **[IMPORT]**: Imports non utilisés

## Faux positifs possibles

Certains éléments peuvent être signalés à tort:
- Méthodes appelées via callbacks Tkinter (`on_show`, `on_closing`)
- Méthodes appelées par réflexion ou dynamiquement
- Points d'entrée (`main`, `run`)
- Hooks de cycle de vie
- Méthodes de protocole (dunder methods)

Ces faux positifs sont gérés via le fichier `.vulture_whitelist.py`.

## Architecture du script

```
scripts/
├── find_dead_code.py          # Script principal
└── README_DEAD_CODE.md         # Cette documentation

.vulture_whitelist.py           # Liste blanche des faux positifs
```

## Exemple de sortie

```
[INFO] Scanning for dead code in: e:\4_IT\40_IT-Projets\PhotoTwin_App\src
       Min confidence: 60%
       ============================================================

[OK] No dead code found!

[OK] Report saved to: dead_code_report.md
```

## Intégration CI/CD

Vous pouvez intégrer ce script dans votre pipeline CI/CD:

```bash
# Exécuter l'analyse (ne pas échouer le build)
python scripts/find_dead_code.py --min-confidence 70 --report dead_code_report.md || true
```

## Maintenance

Exécuter ce script régulièrement après:
- Refactorisation importante
- Suppression de fonctionnalités
- Nettoyage de code
- Avant une release majeure

## Bibliothèque utilisée

- **vulture**: https://github.com/jendrikseipp/vulture
- Analyse statique AST (Abstract Syntax Tree)
- Détection précise avec peu de faux positifs
- Supporte Python 3.6+
