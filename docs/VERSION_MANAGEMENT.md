# Version Management Guide

PhotoTwin uses [Semantic Versioning (SemVer)](https://semver.org/) for version management.

## Version Format

**MAJOR.MINOR.PATCH** (e.g., `1.2.0`)

- **MAJOR**: Incompatible changes, major refactoring, breaking changes
- **MINOR**: New features, backwards compatible improvements
- **PATCH**: Bug fixes, small improvements, documentation updates

## Current Version

**v1.2.0** - Refactor: Decompose complex functions into smaller methods

## Version Files

- **`src/version.py`**: Centralized version information
- **`CHANGELOG.md`**: Detailed changelog following Keep a Changelog format
- **`bump_version.py`**: Automation script for version bumping

## Bumping Versions

### Using the Automation Script

```bash
# For bug fixes and small improvements (1.2.0 → 1.2.1)
python bump_version.py patch "Fix: description of the fix"

# For new features (1.2.0 → 1.3.0)
python bump_version.py minor "Add: new feature description"

# For breaking changes (1.2.0 → 2.0.0)
python bump_version.py major "Breaking: major change description"
```

### What the Script Does

1. Updates `src/version.py` with new version number
2. Updates `CHANGELOG.md` with new entry
3. Prompts to create a git tag
4. Optionally commits changes

### Manual Version Update

If you need to update manually:

1. Edit `src/version.py`:
   ```python
   __version__ = "1.3.0"
   __version_info__ = (1, 3, 0)
   ```

2. Add entry to `VERSION_HISTORY` in `src/version.py`

3. Update `CHANGELOG.md` with new entry

4. Commit and tag:
   ```bash
   git add src/version.py CHANGELOG.md
   git commit -m "chore: Bump version to 1.3.0"
   git tag -a v1.3.0 -m "Release 1.3.0: Description"
   ```

## Version History

| Version | Date | Type | Description |
|---------|------|------|-------------|
| **1.2.0** | 2025-01-14 | MINOR | Decompose complex functions |
| **1.1.0** | 2025-01-14 | MINOR | Modularize code (MVC) |
| **1.0.0** | 2025-01-14 | MAJOR | Initial monolithic release |

## Git Tags

All releases are tagged in git with the format `vX.Y.Z`.

```bash
# List all tags
git tag -n

# View specific tag
git show v1.2.0

# Push tags to remote
git push origin v1.2.0
# Or push all tags
git push origin --tags
```

## Accessing Version in Code

```python
# Import version
from src.version import __version__, get_version, format_version

# Get version string
version = get_version()  # "1.2.0"

# Get formatted version
formatted = format_version()  # "v1.2.0"
formatted_custom = format_version(prefix="version ")  # "version 1.2.0"

# Get version tuple
from src.version import __version_info__
major, minor, patch = __version_info__  # (1, 2, 0)

# In constants
from src.config.constants import VERSION, APP_NAME
title = f"{APP_NAME} {VERSION}"  # "PhotoTwin v1.2.0"
```

## Version Strategy for PhotoTwin

### PATCH (x.x.X)
- Bug fixes
- Documentation updates
- Small refactoring (no new features)
- Performance improvements (minor)
- Test additions

### MINOR (x.X.0)
- New features
- Significant refactoring
- UI improvements
- New configuration options
- Backwards compatible changes

### MAJOR (X.0.0)
- Breaking API changes
- Major architecture changes
- Framework migration (e.g., tkinter → Qt)
- New major features changing scope (e.g., video support)

## Planned Versions

Based on CLAUDE.md TODO list:

| Version | Type | Feature/Change |
|---------|------|----------------|
| 1.3.0 | MINOR | Threading for non-blocking UI |
| 1.3.1 | PATCH | Unit tests implementation |
| 1.4.0 | MINOR | Robust error handling |
| 1.5.0 | MINOR | External configuration (settings.yaml) |
| 1.6.0 | MINOR | Undo/Redo system |
| 1.7.0 | MINOR | Batch operations |
| 1.8.0 | MINOR | Export results (CSV, JSON, HTML) |
| 2.0.0 | MAJOR | Major UI refactor or framework change |

## Best Practices

1. **Always update CHANGELOG.md** when bumping version
2. **Create git tags** for all releases
3. **Use descriptive commit messages** for version bumps
4. **Test thoroughly** before bumping MINOR or MAJOR
5. **Document breaking changes** clearly in CHANGELOG
6. **Follow semantic versioning strictly**

## References

- [Semantic Versioning](https://semver.org/)
- [Keep a Changelog](https://keepachangelog.com/)
- [Conventional Commits](https://www.conventionalcommits.org/)
