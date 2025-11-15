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

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please check [docs/README.md](docs/README.md) for development guidelines.

---

**Need Help?** Check the [full documentation](docs/README.md) or open an issue on GitHub.
