#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Version bumping script for PhotoTwin Application

This script automatically updates the version number following Semantic Versioning.

Usage:
    python bump_version.py <bump_type> <resume> [description]

Arguments:
    bump_type     Type of version bump: major, minor, or patch
    resume        Short description for VERSION_HISTORY (e.g., "feat: Add user preferences")
    description   Optional detailed changelog content (multiline text or file path)

Examples:
    # Simple bump with short description
    python bump_version.py patch "fix: Fix Skip button behavior"
    python bump_version.py minor "feat: Add user preferences persistence"

    # Bump with detailed changelog inline (use quotes for multiline)
    python bump_version.py minor "feat: Add preferences" "### Added
- User preferences persistence
- Automatic save/restore
### Changed
- Window geometry restored on startup"

    # Bump with detailed changelog from file
    python bump_version.py minor "feat: Add preferences" changelog_details.txt
"""

import re
import sys
import subprocess
from pathlib import Path


def read_version_file():
    """Read the current version from version.py"""
    version_file = Path("src/version.py")
    if not version_file.exists():
        print("Error: src/version.py not found")
        sys.exit(1)

    content = version_file.read_text(encoding='utf-8')

    # Extract version
    version_match = re.search(r'__version__\s*=\s*"(\d+\.\d+\.\d+)"', content)
    if not version_match:
        print("Error: Could not find version in src/version.py")
        sys.exit(1)

    return content, version_match.group(1)


def parse_version(version_str):
    """Parse version string into tuple"""
    parts = version_str.split('.')
    return int(parts[0]), int(parts[1]), int(parts[2])


def bump_version(current_version, bump_type):
    """Bump version based on type (major, minor, patch)"""
    major, minor, patch = parse_version(current_version)

    if bump_type == "major":
        major += 1
        minor = 0
        patch = 0
    elif bump_type == "minor":
        minor += 1
        patch = 0
    elif bump_type == "patch":
        patch += 1
    else:
        print(f"Error: Invalid bump type '{bump_type}'. Use: major, minor, or patch")
        sys.exit(1)

    return f"{major}.{minor}.{patch}"


def update_version_file(content, old_version, new_version, resume):
    """Update version.py with new version"""
    # Update __version__
    content = re.sub(
        r'__version__\s*=\s*"[^"]+"',
        f'__version__ = "{new_version}"',
        content
    )

    # Update __version_info__
    major, minor, patch = parse_version(new_version)
    content = re.sub(
        r'__version_info__\s*=\s*\([^)]+\)',
        f'__version_info__ = ({major}, {minor}, {patch})',
        content
    )

    # Update VERSION_HISTORY
    history_pattern = r'(VERSION_HISTORY\s*=\s*\{[^}]+)'
    history_match = re.search(history_pattern, content, re.DOTALL)

    if history_match:
        # Add new entry before closing brace
        new_entry = f'    "{new_version}": "{resume}",\n'
        content = re.sub(
            r'(\})',
            f'{new_entry}}}',
            content,
            count=1
        )

    return content


def update_changelog(new_version, resume, description=None):
    """
    Update or create CHANGELOG.md

    Args:
        new_version: Version number (e.g., "1.5.0")
        resume: Short description for version history
        description: Optional detailed changelog content
    """
    changelog_file = Path("CHANGELOG.md")

    from datetime import datetime
    date_str = datetime.now().strftime('%Y-%m-%d')

    # If detailed changelog provided, use it
    if description:
        new_entry = f"""## [{new_version}] - {date_str}

{description}

"""
    else:
        # Fallback to simple format
        new_entry = f"""## [{new_version}] - {date_str}

### {resume.split(':')[0] if ':' in resume else 'Changed'}
- {resume}

"""

    if changelog_file.exists():
        content = changelog_file.read_text(encoding='utf-8')
        # Insert after header
        if "# Changelog" in content:
            content = content.replace("# Changelog\n\n", f"# Changelog\n\n{new_entry}")
        else:
            content = new_entry + content
    else:
        content = f"""# Changelog

All notable changes to PhotoTwin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

{new_entry}"""

    changelog_file.write_text(content, encoding='utf-8')


def create_git_tag(version, resume):
    """Create git tag for the new version"""
    try:
        # Check if there are uncommitted changes
        result = subprocess.run(
            ['git', 'status', '--porcelain'],
            capture_output=True,
            text=True,
            check=True
        )

        if result.stdout.strip():
            print("\nWarning: There are uncommitted changes.")
            print("Please commit changes before creating a tag.")
            response = input("Do you want to commit changes now? [y/N]: ")

            if response.lower() == 'y':
                # Stage version files
                subprocess.run(['git', 'add', 'src/version.py', 'CHANGELOG.md'], check=True)

                # Commit
                commit_msg = f"chore: Bump version to {version}"
                subprocess.run(['git', 'commit', '-m', commit_msg], check=True)
                print(f"[OK] Changes committed: {commit_msg}")
            else:
                print("Skipping git tag creation.")
                return

        # Create annotated tag
        tag_name = f"v{version}"
        tag_message = f"Release {version}: {resume}"

        subprocess.run(
            ['git', 'tag', '-a', tag_name, '-m', tag_message],
            check=True
        )

        print(f"[OK] Git tag created: {tag_name}")
        print(f"\nTo push the tag, run:")
        print(f"  git push origin {tag_name}")

    except subprocess.CalledProcessError as e:
        print(f"Error creating git tag: {e}")
    except FileNotFoundError:
        print("Warning: git not found. Skipping tag creation.")


def main():
    """Main function"""
    # Check command line arguments
    if len(sys.argv) < 3:
        print("Error: Missing required arguments")
        print("\nUsage: python bump_version.py <bump_type> <resume> [description]")
        print("\nArguments:")
        print("  bump_type     Type of version bump: major, minor, or patch")
        print("  resume        Short description for VERSION_HISTORY")
        print("  description   Optional detailed changelog content (multiline or file path)")
        print("\nExamples:")
        print('  python bump_version.py patch "fix: Fix Skip button"')
        print('  python bump_version.py minor "feat: Add preferences" "### Added\\n- Feature 1"')
        print('  python bump_version.py minor "feat: Add preferences" changelog_details.txt')
        sys.exit(1)

    # Parse arguments
    bump_type = sys.argv[1]
    resume = sys.argv[2]
    description = sys.argv[3] if len(sys.argv) > 3 else None

    # Validate bump type
    if bump_type not in ['major', 'minor', 'patch']:
        print(f"Error: Invalid bump type '{bump_type}'. Use: major, minor, or patch")
        sys.exit(1)

    # Process description if provided
    detailed_changelog = None
    if description:
        # Check if it's a file path
        desc_path = Path(description)
        if desc_path.exists() and desc_path.is_file():
            # Read from file
            detailed_changelog = desc_path.read_text(encoding='utf-8').strip()
            print(f"[OK] Loaded changelog details from: {description}")
        else:
            # Use as inline content
            detailed_changelog = description
            print("[OK] Using inline changelog details")

    # Read current version
    content, current_version = read_version_file()
    print(f"Current version: {current_version}")

    # Calculate new version
    new_version = bump_version(current_version, bump_type)
    print(f"New version: {new_version}")

    # Confirm
    response = input(f"\nBump version from {current_version} to {new_version}? [y/N]: ")
    if response.lower() != 'y':
        print("Cancelled.")
        sys.exit(0)

    # Update version.py
    new_content = update_version_file(content, current_version, new_version, resume)
    version_file = Path("src/version.py")
    version_file.write_text(new_content, encoding='utf-8')
    print(f"[OK] Updated: src/version.py")

    # Update CHANGELOG.md with details if provided
    update_changelog(new_version, resume, detailed_changelog)
    print(f"[OK] Updated: CHANGELOG.md")

    # Ask about git tag
    create_tag = input("\nCreate git tag? [Y/n]: ")
    if create_tag.lower() != 'n':
        create_git_tag(new_version, resume)

    print(f"\n🎉 Version bumped successfully to {new_version}!")


if __name__ == "__main__":
    main()
