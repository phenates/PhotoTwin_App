#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dead Code Detector for PhotoTwin Application

Detects unused functions, methods, and classes in the codebase.
Uses static analysis with the 'vulture' library for accurate detection.

Usage:
    python scripts/find_dead_code.py [--min-confidence CONFIDENCE]

Options:
    --min-confidence: Minimum confidence level (0-100, default: 60)
                     Higher values = fewer false positives
"""

import argparse
import subprocess
import sys
from pathlib import Path


def check_vulture_installed():
    """Check if vulture is installed, install if not."""
    try:
        import vulture
        return True
    except ImportError:
        print("[INFO] 'vulture' library not found. Installing...")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "vulture"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print("[OK] 'vulture' installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("[ERROR] Failed to install 'vulture'")
            print("   Please install manually: pip install vulture")
            return False


def run_dead_code_analysis(min_confidence=60):
    """
    Run dead code analysis using vulture.

    Args:
        min_confidence: Minimum confidence level (0-100)

    Returns:
        tuple: (dead_items, total_dead_lines)
    """
    # Get project root (parent of scripts/)
    project_root = Path(__file__).parent.parent

    # Directories to scan
    src_dir = project_root / "src"

    if not src_dir.exists():
        print(f"[ERROR] Source directory not found: {src_dir}")
        return [], 0

    print(f"[INFO] Scanning for dead code in: {src_dir}")
    print(f"       Min confidence: {min_confidence}%")
    print(f"       {'='*60}")

    # Import vulture after ensuring it's installed
    from vulture import Vulture

    # Create vulture instance
    v = Vulture()

    # Scan the source directory
    v.scan(str(src_dir))

    # Collect results by category
    dead_items = {
        'classes': [],
        'functions': [],
        'methods': [],
        'properties': [],
        'variables': [],
        'attributes': [],
        'imports': []
    }

    total_dead_lines = 0

    for item in v.get_unused_code(min_confidence=min_confidence):
        # Calculate relative path from project root
        try:
            rel_path = Path(item.filename).relative_to(project_root)
        except ValueError:
            rel_path = Path(item.filename)

        item_info = {
            'name': item.name,
            'file': str(rel_path),
            'line': item.first_lineno,
            'confidence': item.confidence,
            'type': item.typ
        }

        # Categorize by type
        if item.typ == 'class':
            dead_items['classes'].append(item_info)
        elif item.typ == 'function':
            dead_items['functions'].append(item_info)
        elif item.typ == 'method':
            dead_items['methods'].append(item_info)
        elif item.typ == 'property':
            dead_items['properties'].append(item_info)
        elif item.typ == 'variable':
            dead_items['variables'].append(item_info)
        elif item.typ == 'attribute':
            dead_items['attributes'].append(item_info)
        elif item.typ == 'import':
            dead_items['imports'].append(item_info)

        total_dead_lines += 1

    return dead_items, total_dead_lines


def print_results(dead_items, total_dead_lines):
    """
    Print analysis results in a formatted manner.

    Args:
        dead_items: Dictionary of dead code items by category
        total_dead_lines: Total number of dead code items found
    """
    if total_dead_lines == 0:
        print("\n[OK] No dead code found!")
        return

    print(f"\n[WARNING] Found {total_dead_lines} potential dead code item(s)\n")

    # Print by category
    categories = [
        ('classes', 'Unused Classes', '[CLASS]'),
        ('functions', 'Unused Functions', '[FUNC]'),
        ('methods', 'Unused Methods', '[METHOD]'),
        ('properties', 'Unused Properties', '[PROP]'),
        ('attributes', 'Unused Attributes', '[ATTR]'),
        ('variables', 'Unused Variables', '[VAR]'),
        ('imports', 'Unused Imports', '[IMPORT]')
    ]

    for category, title, icon in categories:
        items = dead_items[category]
        if not items:
            continue

        print(f"\n{icon} {title} ({len(items)})")
        print(f"{'='*60}")

        # Sort by file, then by line number
        items_sorted = sorted(items, key=lambda x: (x['file'], x['line']))

        for item in items_sorted:
            print(f"  - {item['name']}")
            print(f"    File: {item['file']}:{item['line']}")
            print(f"    Confidence: {item['confidence']}%")
            print()

    # Summary
    print(f"\n{'='*60}")
    print("Summary by Category:")
    print(f"{'='*60}")
    for category, title, icon in categories:
        count = len(dead_items[category])
        if count > 0:
            print(f"  {icon} {title}: {count}")

    print(f"\n[INFO] Total items to review: {total_dead_lines}")
    print("\n[NOTE] Some items may be false positives (e.g., methods called")
    print("       via reflection, callbacks, or external tools). Review carefully!")


def save_report(dead_items, total_dead_lines, output_file):
    """
    Save analysis results to a file.

    Args:
        dead_items: Dictionary of dead code items by category
        total_dead_lines: Total number of dead code items found
        output_file: Path to output file
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Dead Code Analysis Report\n\n")
        f.write(f"Total items found: {total_dead_lines}\n\n")

        categories = [
            ('classes', 'Unused Classes'),
            ('functions', 'Unused Functions'),
            ('methods', 'Unused Methods'),
            ('properties', 'Unused Properties'),
            ('attributes', 'Unused Attributes'),
            ('variables', 'Unused Variables'),
            ('imports', 'Unused Imports')
        ]

        for category, title in categories:
            items = dead_items[category]
            if not items:
                continue

            f.write(f"\n## {title} ({len(items)})\n\n")

            # Sort by file, then by line number
            items_sorted = sorted(items, key=lambda x: (x['file'], x['line']))

            for item in items_sorted:
                f.write(f"- **{item['name']}** ({item['confidence']}% confidence)\n")
                f.write(f"  - File: `{item['file']}:{item['line']}`\n\n")

    print(f"\n[OK] Report saved to: {output_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Detect dead code in PhotoTwin codebase"
    )
    parser.add_argument(
        '--min-confidence',
        type=int,
        default=60,
        help="Minimum confidence level (0-100, default: 60)"
    )
    parser.add_argument(
        '--report',
        type=str,
        help="Save report to file (e.g., dead_code_report.md)"
    )

    args = parser.parse_args()

    # Validate confidence range
    if not 0 <= args.min_confidence <= 100:
        print("[ERROR] --min-confidence must be between 0 and 100")
        sys.exit(1)

    # Check if vulture is installed
    if not check_vulture_installed():
        sys.exit(1)

    # Run analysis
    dead_items, total_dead_lines = run_dead_code_analysis(args.min_confidence)

    # Print results
    print_results(dead_items, total_dead_lines)

    # Save report if requested
    if args.report:
        save_report(dead_items, total_dead_lines, args.report)

    # Return success (don't fail on dead code found, just report it)
    sys.exit(0)


if __name__ == "__main__":
    main()
