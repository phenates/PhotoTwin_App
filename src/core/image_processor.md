# Plan d'implémentation pour la mise en cache des hachages des images

## Objectif
Ajouter une mise en cache des hachages des images pour améliorer les performances et réduire les calculs redondants.

## Étapes

1. **Ajouter un dictionnaire de cache**
   - Ajouter un dictionnaire de cache dans la classe `ImageHashProcessor` pour stocker les hachages des images déjà calculés.

2. **Modifier la méthode `compute_image_hash`**
   - Vérifier si le hachage de l'image est déjà dans le cache avant de le calculer.
   - Si le hachage est dans le cache, retourner le hachage mis en cache.
   - Sinon, calculer le hachage, le stocker dans le cache, puis le retourner.

3. **Modifier la méthode `parallel_process_image_hashes`**
   - Utiliser la méthode `compute_image_hash` modifiée pour bénéficier de la mise en cache.

4. **Tester les modifications**
   - Ajouter des tests pour vérifier que la mise en cache fonctionne correctement et que les performances sont améliorées.

## Détails de l'implémentation

### 1. Ajouter un dictionnaire de cache

```python
class ImageHashProcessor:
    def __init__(self):
        self.cache = {}
```

### 2. Modifier la méthode `compute_image_hash`

```python
def compute_image_hash(self, image_path, hash_size):
    if image_path in self.cache:
        return image_path, self.cache[image_path]

    # Calculer le hachage
    image = Image.open(image_path)
    image = image.resize((hash_size, hash_size), Image.LANCZOS)
    image_hash = imagehash.phash(image)

    # Stocker dans le cache
    self.cache[image_path] = image_hash

    return image_path, image_hash
```

### 3. Modifier la méthode `parallel_process_image_hashes`

```python
def parallel_process_image_hashes(self, image_paths, hash_size, max_workers=None):
    hashes = {}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = executor.map(
            lambda path: self.compute_image_hash(path, hash_size),
            image_paths
        )
        for path, hash_val in results:
            hashes[path] = hash_val
    return hashes
```

### 4. Tester les modifications

- Ajouter des tests unitaires pour vérifier que la mise en cache fonctionne correctement.
- Mesurer les performances avant et après l'ajout de la mise en cache pour vérifier les améliorations.

## Conclusion

Ce plan d'implémentation permettra d'ajouter une mise en cache des hachages des images, améliorant ainsi les performances et réduisant les calculs redondants.
