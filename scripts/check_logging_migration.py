#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script to check logging migration status.

This script scans the codebase for old-style logging calls
and reports migration progress.

Usage:
    python scripts/check_logging_migration.py
"""

import os
import re
import sys
from pathlib import Path
from collections import defaultdict

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def scan_file(filepath):
    """
    Scan a Python file for old-style logging calls.

    Returns:
        dict: Counts of different logging patterns
    """
    patterns = {
        'print': r'\bprint\s*\(',
        'logger': r'\blogger\.\w+\(',
        'Messagebox': r'\bMessagebox\.\w+\(',
        'notifier': r'\bnotifier\.\w+\(',
    }

    counts = defaultdict(int)

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

            for name, pattern in patterns.items():
                matches = re.findall(pattern, content)
                counts[name] = len(matches)
    except Exception as e:
        print(f"Error reading {filepath}: {e}")

    return counts


def main():
    """Main function to scan all Python files."""
    project_root = Path(__file__).parent.parent
    src_dir = project_root / 'src'

    # Files to scan
    python_files = list(src_dir.rglob('*.py'))

    # Exclude certain files
    excluded_patterns = ['__pycache__', 'app_notifier.py', 'logger.py']
    python_files = [
        f for f in python_files
        if not any(pattern in str(f) for pattern in excluded_patterns)
    ]

    print("=" * 70)
    print("LOGGING MIGRATION STATUS CHECK")
    print("=" * 70)
    print()

    # Scan all files
    total_counts = defaultdict(int)
    file_details = []

    for filepath in python_files:
        counts = scan_file(filepath)

        # Sum totals
        for key, count in counts.items():
            total_counts[key] += count

        # Store files with old-style logging
        old_style_total = counts['print'] + counts['logger'] + counts['Messagebox']
        if old_style_total > 0 or counts['notifier'] > 0:
            rel_path = filepath.relative_to(project_root)
            file_details.append((rel_path, counts, old_style_total))

    # Sort by number of old-style calls (descending)
    file_details.sort(key=lambda x: x[2], reverse=True)

    # Display results
    print("📊 OVERALL STATISTICS")
    print("-" * 70)
    print(f"Total files scanned: {len(python_files)}")
    print()
    print("Old-style logging:")
    print(f"  • print()     : {total_counts['print']}")
    print(f"  • logger.*()  : {total_counts['logger']}")
    print(f"  • Messagebox.*: {total_counts['Messagebox']}")
    print(f"  TOTAL OLD     : {total_counts['print'] + total_counts['logger'] + total_counts['Messagebox']}")
    print()
    print("New-style logging:")
    print(f"  ✅ notifier.*(): {total_counts['notifier']}")
    print()

    # Calculate migration progress
    total_old = total_counts['print'] + total_counts['logger'] + total_counts['Messagebox']
    total_new = total_counts['notifier']
    total_all = total_old + total_new

    if total_all > 0:
        progress = (total_new / total_all) * 100
        print(f"📈 MIGRATION PROGRESS: {progress:.1f}% ({total_new}/{total_all} calls migrated)")
    else:
        print("No logging calls found")

    print()
    print("=" * 70)
    print("📁 FILES REQUIRING MIGRATION (sorted by priority)")
    print("=" * 70)
    print()

    # Display file details
    for rel_path, counts, old_total in file_details:
        if old_total > 0:
            priority = "🔴 HIGH" if old_total >= 10 else "🟡 MEDIUM" if old_total >= 5 else "🟢 LOW"
            print(f"{priority:12} | {str(rel_path):50} | Old: {old_total:3} | New: {counts['notifier']:3}")
            if counts['print'] > 0:
                print(f"               - print(): {counts['print']}")
            if counts['logger'] > 0:
                print(f"               - logger.*(): {counts['logger']}")
            if counts['Messagebox'] > 0:
                print(f"               - Messagebox.*: {counts['Messagebox']}")
            print()

    # Files already migrated
    migrated_files = [
        (rel_path, counts)
        for rel_path, counts, old_total in file_details
        if old_total == 0 and counts['notifier'] > 0
    ]

    if migrated_files:
        print()
        print("=" * 70)
        print("✅ FULLY MIGRATED FILES")
        print("=" * 70)
        print()
        for rel_path, counts in migrated_files:
            print(f"  ✅ {str(rel_path):50} | notifier calls: {counts['notifier']}")
        print()

    # Summary and recommendations
    print()
    print("=" * 70)
    print("💡 RECOMMENDATIONS")
    print("=" * 70)
    print()

    if total_old == 0:
        print("🎉 Migration complete! All logging calls use the unified system.")
    elif progress >= 50:
        print("✅ Good progress! More than half of the logging calls are migrated.")
        print("   Continue migrating the remaining files in priority order.")
    else:
        print("⚠️  Migration just started. Recommended action plan:")
        print("   1. Start with HIGH priority files (most occurrences)")
        print("   2. Use the guide: .claude/LOGGING_MIGRATION_GUIDE.md")
        print("   3. Test after each file migration")

    print()
    print("📚 Resources:")
    print("   • Migration guide: .claude/LOGGING_MIGRATION_GUIDE.md")
    print("   • System summary : .claude/UNIFIED_LOGGING_SUMMARY.md")
    print("   • Demo app       : examples/logging_demo.py")
    print()


if __name__ == "__main__":
    main()
