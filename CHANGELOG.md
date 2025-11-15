# Changelog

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
- Split `find_and_move_process()` (86 lines → 10 focused methods)
- Split `open_help()` (115 lines → 6 methods + external HTML template)
- Extract `get_image_date()` into new `ExifReader` class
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
- `src/ui/main_window.py` - UIManager (461 lines)
- `src/ui/rename_window.py` - RenameWindow (177 lines)
- `src/core/image_processor.py` - ImageProcessor (79 lines)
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
