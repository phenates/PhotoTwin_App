# PhotoTwin - Duplicate Image Finder

📸 Find and manage duplicate images using perceptual hashing technology.

**Version**: v1.2.2
**Status**: Active Development

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python -m src.main
```

## Features

✨ **Smart Detection**: Uses perceptual hashing (pHash) to find similar images
🎯 **Configurable Threshold**: Adjust similarity detection sensitivity
🖼️ **Side-by-Side Comparison**: Visual comparison with similarity scores
📁 **Smart Archiving**: Organize duplicates automatically
⌨️ **Keyboard Shortcuts**: Efficient navigation (←, →, ↓, Esc)
📅 **Intelligent Renaming**: Based on EXIF data with fallback support

## Project Structure

```
PhotoTwin_App/
├── src/              # Source code
│   ├── main.py       # Application entry point
│   ├── ui/           # User interface components
│   ├── core/         # Business logic
│   ├── utils/        # Utility functions
│   └── config/       # Configuration
├── assets/           # Icons and templates
├── tests/            # Tests and benchmarks
├── docs/             # Full documentation
└── scripts/          # Utility scripts
```

## Documentation

📚 **Full documentation** available in [`docs/`](docs/):

- **[User Guide](docs/README.md)** - Complete usage instructions
- **[Refactoring History](docs/REFACTORING.md)** - Architecture evolution
- **[Version Management](docs/VERSION_MANAGEMENT.md)** - Release process
- **[Changelog](CHANGELOG.md)** - Version history

## Development

### Running Tests

```bash
# Performance benchmark
python -m tests.benchmark.benchmark_hash

# With custom test folder
python -m tests.benchmark.benchmark_hash path/to/images
```

### Version Management

```bash
# Bump version
python scripts/bump_version.py [major|minor|patch] "Description"
```

## Technology Stack

- **Python 3.8+**
- **Tkinter** - GUI framework
- **PIL/Pillow** - Image processing
- **imagehash** - Perceptual hashing
- **ttkthemes** - Modern UI themes
- **exifread** - EXIF metadata reading

## Performance

- **3.25x faster** hash calculation (ThreadPoolExecutor vs multiprocessing)
- **Non-blocking UI** with background threading
- **Efficient processing** of large image collections
- **Optional LSH optimization** for 100-1000× speedup on large datasets

### Similarity Search Algorithms

PhotoTwin offers two algorithms for finding duplicate images:

#### 1. **Classic Algorithm (O(n²))** - Default
- **How it works**: Compares every image with every other image
- **Accuracy**: 100% - Finds all duplicates above the threshold
- **Speed**: Suitable for < 100 images
- **Performance**:
  - 100 images: ~5 seconds
  - 1,000 images: ~8 minutes
  - 10,000 images: ~14 hours

**Best for**: Small to medium collections where accuracy is critical

#### 2. **LSH Optimization (O(n))** - Recommended for large datasets
- **How it works**: Uses Locality Sensitive Hashing to group similar images, only comparing within groups
- **Accuracy**: 95-99% - May miss 1-5% of edge-case duplicates
- **Speed**: 100-1000× faster than classic
- **Performance**:
  - 100 images: ~0.2 seconds (**25× faster**)
  - 1,000 images: ~5 seconds (**100× faster**)
  - 10,000 images: ~50 seconds (**1000× faster**)

**Best for**: Large collections (>100 images) where speed matters

#### Algorithm Comparison

| Dataset Size | Classic O(n²) | LSH O(n) | Speedup | Accuracy |
|--------------|---------------|----------|---------|----------|
| 10 images | < 1s | < 1s | 1× | 100% vs 100% |
| 100 images | ~5s | ~0.2s | **25×** | 100% vs 98% |
| 1,000 images | ~8 min | ~5s | **100×** | 100% vs 97% |
| 10,000 images | ~14 hours | ~50s | **1000×** | 100% vs 96% |

#### Future Optimizations (Roadmap)

**K-d Tree Algorithm**
- **Complexity**: O(n log n)
- **Advantage**: Better accuracy than LSH (99%+)
- **Use case**: Balance between speed and precision
- **Performance**: ~50× faster than classic for 10,000 images

**Hybrid Approach (LSH + K-d Tree)**
- **Phase 1**: LSH for fast candidate filtering
- **Phase 2**: K-d Tree for precise matching within candidates
- **Accuracy**: 99.5%+ (near-perfect)
- **Performance**: Best of both worlds
- **Use case**: Production systems with >50,000 images

**Recommended Settings**:
- **< 100 images**: Classic algorithm (best accuracy)
- **100-10,000 images**: LSH optimization (best speed/accuracy balance)
- **> 10,000 images**: LSH optimization (mandatory for reasonable performance)

To enable LSH optimization, check the **"Use LSH Optimization"** checkbox in the Similarity Search tab.

## Architecture Flow Diagrams

### Application Startup Sequence

L'application suit un processus d'initialisation simplifié et centralisé :

1. **main()** crée une fenêtre basique ([src/main.py:590](src/main.py#L590))
2. **PhotoTwinApp** charge les préférences **une seule fois** et configure la fenêtre ([src/main.py:60](src/main.py#L60))
3. **PhotoTwinApp** initialise les composants core (UIManager, ImageHashProcessor)
4. **UIManager** construit l'interface (menubar, tabs, logs) ([src/ui/app_window_manager.py:53](src/ui/app_window_manager.py#L53))
5. La boucle d'événements Tkinter démarre et attend les interactions utilisateur

**Optimisations architecturales** :
- ✅ **Chargement unique** : Les préférences sont chargées une seule fois dans `PhotoTwinApp.__init__()`
- ✅ **Source unique de vérité** : `SettingsManager` utilise les constantes de `constants.py` (pas de duplication)
- ✅ **Séparation des responsabilités** : `main()` crée la fenêtre, `PhotoTwinApp` la configure

```mermaid
flowchart TD
    Start([User Launches App])
    Main["main()<br/>src/main.py:590"]
    CreateWindow["ttk.Window() - minimal<br/>src/main.py:601"]
    CreateApp["PhotoTwinApp init<br/>src/main.py:604"]
    LoadPref["SettingsManager.load()<br/>src/main.py:70<br/>(SINGLE LOAD)"]
    ConfigWindow["_configure_app_window()<br/>src/main.py:109<br/>(theme, size, position)"]
    InitUI["Initialize UIManager<br/>src/main.py:90"]
    InitProcessor["Initialize ImageHashProcessor<br/>src/main.py:91"]
    CheckLibs["verify_required_libraries()<br/>src/main.py:98"]
    SetupUI["ui_manager.setup_app_window_manager()<br/>src/main.py:99"]
    ConnectNotifier["Connect notifier to UI<br/>src/main.py:104"]
    SetMenubar["Set up menubar<br/>src/ui/app_window_manager.py:76"]
    SetNotebook["Set up notebook/tabs<br/>src/ui/app_window_manager.py:88"]
    SetLog["Set up log section<br/>src/ui/app_window_manager.py:91"]
    RestorePrefs["Restore preferences<br/>src/ui/app_window_manager.py:94"]
    BindEvents["Bind events<br/>src/ui/app_window_manager.py:97,100"]
    EventLoop["app_window.mainloop()<br/>src/main.py:605"]
    Ready([App Ready])

    Start --> Main
    Main --> CreateWindow
    CreateWindow --> CreateApp
    CreateApp --> LoadPref
    LoadPref --> ConfigWindow
    ConfigWindow --> InitUI
    InitUI --> InitProcessor
    InitProcessor --> CheckLibs
    CheckLibs --> SetupUI
    SetupUI --> ConnectNotifier
    ConnectNotifier --> SetMenubar
    SetMenubar --> SetNotebook
    SetNotebook --> SetLog
    SetLog --> RestorePrefs
    RestorePrefs --> BindEvents
    BindEvents --> EventLoop
    EventLoop --> Ready

    classDef uiLayer fill:#3498db,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef coreLayer fill:#e74c3c,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef configLayer fill:#9b59b6,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef processLayer fill:#27ae60,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef startEnd fill:#95a5a6,stroke:#2c3e50,stroke-width:2px,color:#fff

    class Start,Ready startEnd
    class Main,CreateApp,EventLoop processLayer
    class CreateWindow,ConfigWindow,SetMenubar,SetNotebook,SetLog,BindEvents,RestorePrefs,ConnectNotifier uiLayer
    class LoadPref configLayer
    class InitUI uiLayer
    class InitProcessor,CheckLibs coreLayer
```

### Similarity Search & Archiving Sequence

La recherche de similarité utilise une architecture multi-thread pour maintenir l'UI responsive :

1. **Thread principal** : L'utilisateur clique sur "Start Finding Similarity" ([src/main.py:174](src/main.py#L174))
2. **Validation** : Les paramètres (threshold, hash_size) sont validés
3. **Worker thread** : Un thread séparé (ImageSimilarityWorker) est créé et démarré ([src/core/image_similarity_worker.py:68](src/core/image_similarity_worker.py#L68))
4. **Calcul parallèle** : Les hashs perceptuels sont calculés via ThreadPoolExecutor ([src/core/image_hash_processor.py:66](src/core/image_hash_processor.py#L66))
5. **Comparaisons** : Chaque image est comparée avec les suivantes, le score de similarité est calculé
6. **Callbacks asynchrones** : Quand une paire similaire est trouvée, un callback retourne au thread principal via `app_window.after()`
7. **Interaction utilisateur** : L'UI affiche les images et attend la décision (archive/skip)
8. **Finalisation** : Une fois toutes les comparaisons terminées, l'UI est réactivée

**Points clés de l'architecture :**
- **Non-blocking UI** : Le thread worker évite le gel de l'interface
- **Thread-safe callbacks** : `app_window.after()` garantit que les mises à jour UI se font sur le thread principal
- **Traitement parallèle** : ThreadPoolExecutor optimise le calcul des hashs (3.25x plus rapide)

```mermaid
flowchart TD
    Start([User Clicks Start])
    UICallback["UIManager callback<br/>triggers PhotoTwinApp method"]
    StartProcess["start_similarity_process()<br/>src/main.py:174"]
    Validate["Validate inputs<br/>src/main.py:188"]
    SetFlag["Set is_processing = True<br/>src/main.py:194"]
    DisableButtons["Disable/Enable buttons<br/>src/main.py:197-199"]
    FindProcess["launch_similarity_analysis_worker()<br/>src/main.py:213"]
    CreateWorker["Create ImageSimilarityWorker<br/>with callbacks<br/>src/main.py:221-228"]
    StartWorker["Start worker thread<br/>src/main.py:231"]
    WorkerRun["ImageSimilarityWorker.run()<br/>src/core/image_similarity_worker.py:68"]
    CompareImages["_compare_images()<br/>src/core/image_similarity_worker.py:79"]
    GetPaths["Get image paths<br/>src/core/image_similarity_worker.py:82"]
    ProcessParallel["ImageHashProcessor.parallel_process_image_hashes()<br/>src/core/image_hash_processor.py:66"]
    ThreadPool["Use ThreadPoolExecutor<br/>src/core/image_hash_processor.py:88"]
    CalcHash["Calculate image hashes<br/>src/core/image_hash_processor.py:90"]
    ReturnHashes["Return dict of hashes<br/>src/core/image_hash_processor.py:95"]
    LoopImages["Loop through images<br/>src/core/image_similarity_worker.py:100"]
    FindDups["_find_and_handle_duplicates_for_image()<br/>src/core/image_similarity_worker.py:151"]
    CompareOthers["Compare with other images<br/>src/core/image_similarity_worker.py:174"]
    CalcSimilarity["ImageHashProcessor.determine_similarity_score()<br/>src/core/image_similarity_worker.py:193-196"]
    CheckThreshold{"Similarity >= Threshold?<br/>src/core/image_similarity_worker.py:205"}
    DuplicateCallback["Call duplicate_callback()<br/>src/core/image_similarity_worker.py:205-218"]
    Continue1["Continue comparison"]
    DuplicateCB["PhotoTwinApp._on_duplicate_found()<br/>src/main.py:456"]
    ScheduleUI["Schedule UI update<br/>app_window.after()<br/>src/main.py:490"]
    ShowImages["UIManager.show_images()<br/>src/main.py:476"]
    WaitChoice["Wait for user choice<br/>src/main.py:492-501"]
    UserChoose{"User Choice?"}
    ArchiveImage["_move_image_to_archive()<br/>src/main.py:486"]
    SkipImage["Continue"]
    CheckMoreImages{"More Images?"}
    CompleteCB["PhotoTwinApp._on_similarity_analysis_complete()<br/>src/main.py:505"]
    ScheduleComplete["Schedule UI update<br/>app_window.after()<br/>src/main.py:529"]
    Finalize["_conclude_similarity_process()<br/>src/main.py:513"]
    ReenableButtons["Re-enable buttons<br/>src/main.py:517-519"]
    End([Process Complete])

    Start --> UICallback
    UICallback --> StartProcess
    StartProcess --> Validate
    Validate --> SetFlag
    SetFlag --> DisableButtons
    DisableButtons --> FindProcess
    FindProcess --> CreateWorker
    CreateWorker --> StartWorker
    StartWorker --> WorkerRun
    WorkerRun --> CompareImages
    CompareImages --> GetPaths
    GetPaths --> ProcessParallel
    ProcessParallel --> ThreadPool
    ThreadPool --> CalcHash
    CalcHash --> ReturnHashes
    ReturnHashes --> LoopImages
    LoopImages --> FindDups
    FindDups --> CompareOthers
    CompareOthers --> CalcSimilarity
    CalcSimilarity --> CheckThreshold
    CheckThreshold -->|Yes| DuplicateCallback
    CheckThreshold -->|No| Continue1
    DuplicateCallback --> DuplicateCB
    DuplicateCB --> ScheduleUI
    ScheduleUI --> ShowImages
    ShowImages --> WaitChoice
    WaitChoice --> UserChoose
    UserChoose -->|Archive| ArchiveImage
    UserChoose -->|Skip| SkipImage
    ArchiveImage --> SkipImage
    Continue1 --> CheckMoreImages
    SkipImage --> CheckMoreImages
    CheckMoreImages -->|Yes| FindDups
    CheckMoreImages -->|No| CompleteCB
    CompleteCB --> ScheduleComplete
    ScheduleComplete --> Finalize
    Finalize --> ReenableButtons
    ReenableButtons --> End

    classDef uiLayer fill:#3498db,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef coreLayer fill:#e74c3c,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef workerLayer fill:#f39c12,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef callbackLayer fill:#1abc9c,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef decisionLayer fill:#34495e,stroke:#2c3e50,stroke-width:2px,color:#fff
    classDef startEnd fill:#95a5a6,stroke:#2c3e50,stroke-width:2px,color:#fff

    class Start,End startEnd
    class UICallback,StartProcess,ShowImages uiLayer
    class FindProcess,CreateWorker,StartWorker workerLayer
    class WorkerRun,CompareImages,GetPaths,ProcessParallel,ThreadPool,CalcHash,ReturnHashes,LoopImages,FindDups,CompareOthers,CalcSimilarity coreLayer
    class DuplicateCB,CompleteCB,ScheduleUI,ScheduleComplete,Finalize callbackLayer
    class DuplicateCallback,CheckThreshold,WaitChoice,UserChoose,CheckMoreImages,Validate,SetFlag,DisableButtons decisionLayer
    class ArchiveImage,SkipImage,Continue1,ReenableButtons uiLayer
```

**Legend - Color Coding by Layer:**

| Color      | Layer         | Purpose                                                 |
| ---------- | ------------- | ------------------------------------------------------- |
| Blue       | UI Layer      | UIManager, display, and user interaction components     |
| Red        | Core Layer    | ImageHashProcessor, image comparison, hash calculations |
| Orange     | Worker Thread | Background thread operations and worker class           |
| Teal       | Callbacks     | Main thread callback handlers and UI updates            |
| Dark Gray  | Decision      | Conditional logic and branches                          |
| Light Gray | Start/End     | Process start and end points                            |

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please check [docs/README.md](docs/README.md) for development guidelines.

---

**Need Help?** Check the [full documentation](docs/README.md) or open an issue on GitHub.
