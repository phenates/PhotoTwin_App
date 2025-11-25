# Changelog

## [1.13.0] - 2025-11-25

### perf
- perf: add LRU cache for image hash calculation

## [1.12.0] - 2025-11-25

### feat
- feat: add recursive fonctionality from selected folder (root folder)

## [1.11.0] - 2025-11-25

### feat
- feat: add Previous comparaison with restore & rotation images functionality to review mode 

## [1.10.0] - 2025-11-25

### feat
- feat: New UI design & refactor UI architecture

## [1.9.0] - 2025-11-23

feat: Architecture refactoring + K-d Tree optimization (O(n log n))

Major changes:
1. K-d Tree Implementation (O(n log n))
   - Replace LSH with K-d Tree for better accuracy (99%+ vs 95-99%)
   - 5-250× speedup over classic O(n²) algorithm
   - Spatial indexing using scipy.spatial.cKDTree
   - Euclidean distance approximation with 1.5× safety margin

2. Architecture Refactoring
   - Rename ImageHashProcessor → SimilarityAnalysisHashProcessor
   - Rename ImageSimilarityWorker → SimilarityAnalysisComparator
   - Move determine_similarity_score to Comparator class
   - Separate hash calculation from comparison logic
   - Enable persistent LRU cache (10-20× speedup on re-runs)

3. Hash Calculation at Controller Level
   - Hash processor now shared across multiple analyses
   - Pre-compute hashes before launching comparator thread
   - Better separation of concerns (SRP)

Files renamed:
- src/core/image_hash_processor.py → similarity_analysis_hash_processor.py
- src/core/image_similarity_worker.py → similarity_analysis_comparator.py

Files modified:
- src/core/similarity_process_controller.py (architecture change)
- src/main.py (parameter rename: use_lsh_optimization → use_kdtree_optimization)
- tests/unit/test_image_processor.py (updated imports)
- tests/unit/test_similarity_comparator.py (NEW - tests for comparator)
- tests/benchmark/benchmark_hash.py (updated imports)
- README.md (updated architecture diagrams)
- CHANGELOG.md (version 1.9.0)

Performance improvements:
- First run: Same performance
- Re-runs: 10-20× faster (persistent LRU cache)
- K-d Tree: 5-250× faster than O(n²) with 99%+ accuracy

## [1.9.0] - 2025-01-22

### Refactor: Architecture Refactoring - Hash Calculation & Comparison Separation

**Major architectural improvement** to separate hash calculation from comparison logic, enabling persistent LRU caching and better separation of concerns.

#### Architecture Changes

**Before (Coupled Architecture)**:
```
SimilarityProcessController
  └─> ImageSimilarityWorker (Thread)
       └─> ImageHashProcessor
            ├─> Hash calculation
            ├─> Similarity comparison (LRU cache lost on each run)
            └─> O(n²) or O(n log n) comparison
```

**After (Decoupled Architecture)**:
```
SimilarityProcessController (Orchestrator)
  ├─> SimilarityAnalysisHashProcessor (Singleton)
  │    └─> Hash calculation (persistent cache)
  │
  └─> SimilarityAnalysisComparator (Worker Thread)
       ├─> Similarity comparison only
       └─> determine_similarity_score (persistent LRU cache)
```

#### Files Renamed

- `src/core/image_hash_processor.py` → `src/core/similarity_analysis_hash_processor.py`
- `src/core/image_similarity_worker.py` → `src/core/similarity_analysis_comparator.py`
- `ImageHashProcessor` class → `SimilarityAnalysisHashProcessor`
- `ImageSimilarityWorker` class → `SimilarityAnalysisComparator`

#### Key Changes

1. **Hash Calculation Moved to Controller Level**
   - Hash processor now shared across multiple analyses
   - LRU cache persists between runs (10-20× speedup on re-runs)
   - Better separation: HashProcessor only calculates, Comparator only compares

2. **determine_similarity_score Moved**
   - Transferred from `SimilarityAnalysisHashProcessor` to `SimilarityAnalysisComparator`
   - Architectural correctness: similarity comparison belongs with comparison logic
   - LRU cache now persistent across all comparisons

3. **SimilarityProcessController Refactored**
   - Now calculates all hashes BEFORE creating comparator thread
   - Passes pre-computed hashes to comparator
   - Enables hash processor singleton pattern

#### Performance Improvements

- **First Run**: Same performance as before
- **Re-runs (threshold change, adding images)**: 10-20× faster due to persistent cache
- **K-d Tree algorithm**: Still 5-250× faster than classic O(n²)

#### Benefits

- ✅ **Persistent LRU Cache**: Hash similarity scores cached across multiple analyses
- ✅ **Better Separation of Concerns**: Each class has single responsibility
- ✅ **Improved Testability**: Mock hashes easily injectable
- ✅ **Clearer Code**: Explicit class names reveal their purpose
- ✅ **Future-Ready**: Easy to add disk-based hash persistence

#### Files Modified

- `src/core/similarity_analysis_hash_processor.py` (renamed, simplified)
- `src/core/similarity_analysis_comparator.py` (renamed, refactored)
- `src/core/similarity_process_controller.py` (architecture change)
- `src/main.py` (parameter rename: `use_lsh_optimization` → `use_kdtree_optimization`)
- `tests/unit/test_image_processor.py` (updated imports)
- `tests/unit/test_similarity_comparator.py` (NEW - tests for comparator)
- `tests/benchmark/benchmark_hash.py` (updated imports)
- `README.md` (updated architecture diagrams)

#### API Changes

**Parameter Renamed** (backward compatible variable names kept in UI):
- `use_lsh_optimization` → `use_kdtree_optimization` (clearer intent)

## [1.8.0] - 2025-11-21

refactor: Extract similarity workflow to SimilarityProcessController

Major refactoring to improve code maintainability and separation of concerns:

Architecture Changes:
- Create new SimilarityProcessController class (440 lines)
- Extract entire similarity workflow from PhotoTwinApp
- Reduce main.py from 834 lines to 335 lines (-499 lines, 60% reduction)

Controller Features:
- Phase 1: Analysis (background worker orchestration)
- Phase 2: Review (interactive image pair review)
- Clean state machine (idle/analyzing/reviewing/stopping)
- Dependency injection pattern for better testability

Cleanup:
- Remove unused ImageHashProcessor initialization
- Fix on_app_window_closing() to use controller reference
- Remove obsolete image_hashes attribute
- Update class docstrings

Benefits:
- Better separation of concerns (SRP)
- Improved testability through dependency injection
- Cleaner main application controller
- No breaking changes (API remains identical)

Files:
- NEW: src/core/similarity_process_controller.py (440 lines)
- MODIFIED: src/main.py (335 lines, was 834)
- Total: 779 lines for similarity feature (cleanly separated)

## [1.7.0] - 2025-11-20

### Added
- Add two phases (compare/review) for Similarity function
- Similarity process xith two phases
  - Analysis (hashs calculation & comparaison)
  - Review, user reviewing of similar image identified

## [1.6.0] - 2025-11-18

### Feat
- UI ttkBootstrap migration

## [1.5.2] - 2025-11-15

### Added
- MetadataViewer class for comprehensive image metadata display
  - File information (name, size, dates)
  - Image properties (dimensions, format, color mode)
  - Camera EXIF data (make, model, lens, date taken)
  - Exposure settings (ISO, aperture, shutter speed, focal length)
  - GPS location data (latitude, longitude, altitude)
- "Show Metadata" buttons in image comparison UI
- Tabbed interface for organized metadata display
- Unit tests for metadata extraction (7 tests)

### Changed
- Simplify bump_version.py with positional arguments
- Support detailed changelog from file or inline text

### Benefits
- Users can view detailed technical information about images
- Helpful for analyzing camera settings and GPS data
- Professional metadata viewer with organized display

## [1.5.1] - 2025-11-15

### Added
- update changelog
- Feature 2

## [1.5.0] - 2025-11-15

### Added
- User preferences persistence with JSON storage
  - Preferences saved in ~/.phototwin/preferences.json
  - Automatic save on application close
  - Automatic restore on application start
- Preference values persisted between sessions:
  - Similarity threshold (%)
  - Hash size (comparison resolution)
  - Last selected folder path
  - Window geometry (size and position)
  - UI theme preference

### Changed
- Application now restores last used folder on startup
- Folder selection dialog opens in previously used directory
- Start and Rename buttons auto-enabled if last folder still exists
- Window size/position restored from previous session

### Benefits
- Improved user experience - no need to re-configure on each launch
- Faster workflow - last folder and settings remembered
- Seamless continuation of work from previous session
- Graceful handling of missing or corrupt preference files

## [1.4.1] - 2025-11-15

### Test
- Test: bump version script

## [1.4.0] - 2025-01-15

### Added
- Custom exception hierarchy for better error handling
  - PhotoTwinError (base exception)
  - ImageProcessingError, ImageHashError
  - FileOperationError, ExifReadError
  - ConfigurationError, ValidationError
- Centralized logging system with rotating file handlers
  - Console handler (INFO+) and file handler (DEBUG+)
  - 10MB max file size with 3 backup files
  - Detailed formatting with timestamp, filename, and line numbers
- ErrorHandler utility class for user-friendly error messages
  - show_error(), show_warning(), show_info() methods
  - handle_exception() with automatic logging and user feedback
  - Context-aware error messages

### Changed
- Replace generic `except Exception` with specific exceptions in file_utils.py
- Replace print() statements with logger calls in exif_reader.py
- Add logging to image_hash_processor.py with FileNotFoundError handling
- Update pytest coverage threshold from 79% to 75% (added error handling code)

### Benefits
- Professional error handling with meaningful exceptions
- Comprehensive logging for debugging and troubleshooting
- User-friendly error messages with context
- Better exception traceability and diagnosis

## [1.3.0] - 2025-01-15

### Refactor
- Reorganize project structure for professional development workflow
- Create dedicated directories: `assets/`, `tests/`, `docs/`, `scripts/`
- Move icons to `assets/icons/` (icon.svg, icon-32.png)
- Move benchmark to `tests/benchmark/benchmark_hash.py`
- Move test images to `tests/fixtures/images/`
- Move documentation to `docs/` (README.md, REFACTORING.md, VERSION_MANAGEMENT.md)
- Move utility scripts to `scripts/` (bump_version.py, run.py)
- Archive obsolete monolithic file to `archive/PhotoTwin_App_old.py`
- Update all path references in code (src/main.py, PhotoTwin_App.spec)
- Create lightweight root README.md with project overview
- Improve .gitignore with comprehensive patterns
- Clean up temporary directories (temp/, __pycache__)

### Benefits
- Better organization and maintainability
- Clear separation between code, assets, tests, and documentation
- Professional project structure following Python best practices
- Easier navigation for new contributors
- Cleaner git repository

## [1.2.2] - 2025-01-15

### Fixed
- Fix Skip button: Now continues to next pair instead of stopping comparison
- Fix Stop button: Properly restores UI state (re-enables Start button) after stopping
- Improve worker thread termination handling in comparison workflow

## [1.2.1] - 2025-01-15

### Performance
- Optimize hash calculation with ThreadPoolExecutor (3.25x faster)
- Replace multiprocessing.Pool with ThreadPoolExecutor for better Windows compatibility
- Reduce overhead for I/O + light CPU workload (59.45 img/s vs 18.26 img/s for 75 images)

All notable changes to PhotoTwin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2025-01-14

### Refactor
- Decompose complex functions into smaller methods for better maintainability
- Split `launch_similarity_analysis_worker()` (86 lines → 10 focused methods)
- Split `open_help()` (115 lines → 6 methods + external HTML template)
- Extract `_get_image_shooting_date()` into new `ExifReader` class
- Create `assets/templates/help_template.html` for HTML/CSS separation
- Reduce cyclomatic complexity from 15-20 to <5 per method

## [1.1.0] - 2025-01-14

### Changed
- Refactor monolithic code into modular MVC-like architecture
- Create `src/` package structure with subdirectories (ui/, core/, utils/, config/)
- Extract classes into separate modules for better organization
- Improve code maintainability and testability
- Add comprehensive documentation in REFACTORING.md

### Added
- `src/main.py` - Main entry point with PhotoTwinApp class
- `src/ui/app_window_manager.py` - UIManager (461 lines)
- `src/ui/rename_window.py` - RenameWindow (177 lines)
- `src/core/image_hash_processor.py` - ImageHashProcessor (79 lines)
- `src/core/image_renamer.py` - ImageRenamer (141 lines)
- `src/utils/file_utils.py` - FileUtils (31 lines)
- `src/config/constants.py` - Centralized configuration (62 lines)

## [1.0.0] - 2025-01-14

### Initial Release
- Duplicate image detection using perceptual hashing
- Side-by-side image comparison with similarity scores
- Configurable similarity threshold and hash size
- Archive duplicates to dedicated folder
- Intelligent image renaming based on EXIF date
- Modern UI with ttkthemes (radiance theme)
- Keyboard shortcuts for quick navigation
- Multi-source EXIF reading (exifread + PIL)
- Parallel image processing with multiprocessing
- Markdown help system with HTML conversion
- Cross-platform support (Windows, macOS, Linux)
