# PhotoTwin  ![](icon.ico)

## Description de l'Application

PhotoTwin est une application Python conçue pour vous aider à gérer et organiser vos collections de photos en identifiant les images similaires ou en double. Elle utilise des algorithmes de hachage d'image avancés pour comparer les images et détecter les similitudes, même lorsque les images ont été légèrement modifiées.

## Fonctionnalités Principales

- **Détection de Similarité** : Compare les images d'un dossier pour identifier celles qui sont similaires
- **Interface Graphique Intuitive** : Interface moderne et facile à utiliser
- **Visualisation Côte à Côte** : Affiche les images similaires pour une comparaison facile
- **Archivage Automatique** : Déplace les doublons dans un dossier d'archive dédié
- **Renommage Intelligent** : Renomme les images selon leur date de prise de vue
- **Raccourcis Clavier** : Navigation rapide avec les touches fléchées
- **Traitement Parallèle** : Optimisé pour traiter rapidement de grandes collections d'images

## Paramètres et Configuration

### Seuil de Similarité
- **Description** : Détermine à quel point deux images doivent être similaires pour être considérées comme des doublons
- **Valeur par défaut** : 95%
- **Plage recommandée** : 85-98%
- **Impact** : 
  - Valeur plus basse : Plus de correspondances, mais risque de faux positifs
  - Valeur plus haute : Moins de correspondances, mais plus précises

### Résolution de Comparaison
- **Description** : Taille de redimensionnement des images pour la comparaison
- **Valeur par défaut** : 8
- **Plage recommandée** : 8-16
- **Impact** :
  - Valeur plus basse : Comparaison plus rapide mais moins précise
  - Valeur plus haute : Comparaison plus précise mais plus lente

## Guide d'Utilisation

1. **Démarrage**
   - Lancez l'application
   - Cliquez sur "Select Image Folder" pour choisir le dossier à analyser

2. **Configuration**
   - Ajustez le seuil de similarité si nécessaire
   - Modifiez la résolution de comparaison selon vos besoins

3. **Analyse des Images**
   - Cliquez sur "Start Finding Similarity"
   - Attendez que l'analyse soit terminée

4. **Gestion des Doublons**
   - Pour chaque paire d'images similaires :
     - Utilisez les flèches ← → pour choisir l'image à archiver
     - Utilisez ↓ pour ignorer la paire
     - Cliquez sur "Open Images" pour une vue détaillée

5. **Renommage des Images**
   - Cliquez sur "Renommer"
   - Sélectionnez le dossier source
   - Ajoutez un suffixe optionnel
   - Lancez le renommage

## Installation

### Prérequis
- Python 3.7 ou supérieur
- Pip (gestionnaire de paquets Python)

### Installation des Dépendances
```bash
pip install -r requirements.txt
```

### Lancement de l'Application
```bash
python PhotoTwin_App.py
```

### Installation en tant qu'Exécutable (Windows)
1. Téléchargez la dernière version depuis la page des releases
2. Extrayez l'archive
3. Lancez PhotoTwin.exe

## Dépendances Principales
- Pillow : Traitement d'images
- ImageHash : Calcul des hashes d'images
- TkInter : Interface graphique
- ExifRead : Lecture des métadonnées EXIF

## Support et Contribution

Pour signaler un bug ou proposer une amélioration, veuillez créer une issue sur le dépôt GitHub.

## Licence

[Type de Licence] - Voir le fichier LICENSE pour plus de détails. 