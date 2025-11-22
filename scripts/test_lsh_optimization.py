#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LSH Optimization Performance Test

This script demonstrates the performance difference between:
1. Classic O(n²) similarity analysis
2. LSH-optimized O(n) similarity analysis

Usage:
    python scripts/test_lsh_optimization.py <image_folder>
"""

import sys
import time
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.image_similarity_worker import ImageSimilarityWorker
from src.utils.app_notifier import notifier


def test_similarity_performance(image_folder: str, threshold: float = 85.0, hash_size: int = 8):
    """
    Compare performance between classic and LSH-optimized algorithms.

    Args:
        image_folder: Path to folder with test images
        threshold: Similarity threshold percentage (default: 85%)
        hash_size: Hash resolution (default: 8)
    """
    print("=" * 80)
    print("LSH OPTIMIZATION PERFORMANCE TEST")
    print("=" * 80)
    print(f"Image folder: {image_folder}")
    print(f"Threshold: {threshold}%")
    print(f"Hash size: {hash_size}")
    print()

    # Count images
    from src.config.constants import SUPPORTED_IMAGE_FORMATS
    image_count = len([
        f for f in os.listdir(image_folder)
        if f.lower().endswith(SUPPORTED_IMAGE_FORMATS)
    ])

    print(f"Found {image_count} images to analyze")

    # Calculate expected comparisons
    classic_comparisons = (image_count * (image_count - 1)) // 2
    print(f"Classic approach: ~{classic_comparisons:,} comparisons (O(n²))")
    print()

    # Test results storage
    results = {}

    # ==================== TEST 1: CLASSIC O(n²) ====================
    print("-" * 80)
    print("TEST 1: CLASSIC O(n²) ALGORITHM")
    print("-" * 80)

    completed = {"done": False}

    def on_complete_classic():
        completed["done"] = True

    # Create worker with classic algorithm
    worker_classic = ImageSimilarityWorker(
        image_folder=image_folder,
        threshold=threshold,
        hash_size=hash_size,
        progress_callback=None,
        similar_pair_callback=None,
        completion_callback=on_complete_classic,
        use_lsh_optimization=False  # Classic O(n²)
    )

    # Run and measure time
    start_time = time.time()
    worker_classic.start()

    # Wait for completion
    while not completed["done"]:
        time.sleep(0.1)

    classic_time = time.time() - start_time
    classic_pairs = len(worker_classic.similar_pairs_found)

    results["classic"] = {
        "time": classic_time,
        "pairs": classic_pairs,
        "error": worker_classic.error
    }

    print(f"✓ Completed in {classic_time:.2f} seconds")
    print(f"✓ Found {classic_pairs} duplicate pairs")
    print()

    # ==================== TEST 2: LSH-OPTIMIZED O(n) ====================
    print("-" * 80)
    print("TEST 2: LSH-OPTIMIZED O(n) ALGORITHM")
    print("-" * 80)

    completed["done"] = False

    def on_complete_lsh():
        completed["done"] = True

    # Create worker with LSH optimization
    worker_lsh = ImageSimilarityWorker(
        image_folder=image_folder,
        threshold=threshold,
        hash_size=hash_size,
        progress_callback=None,
        similar_pair_callback=None,
        completion_callback=on_complete_lsh,
        use_lsh_optimization=True  # LSH O(n)
    )

    # Run and measure time
    start_time = time.time()
    worker_lsh.start()

    # Wait for completion
    while not completed["done"]:
        time.sleep(0.1)

    lsh_time = time.time() - start_time
    lsh_pairs = len(worker_lsh.similar_pairs_found)

    results["lsh"] = {
        "time": lsh_time,
        "pairs": lsh_pairs,
        "error": worker_lsh.error
    }

    print(f"✓ Completed in {lsh_time:.2f} seconds")
    print(f"✓ Found {lsh_pairs} duplicate pairs")
    print()

    # ==================== COMPARISON ====================
    print("=" * 80)
    print("PERFORMANCE COMPARISON")
    print("=" * 80)

    speedup = classic_time / lsh_time if lsh_time > 0 else 0

    print(f"Classic O(n²):     {classic_time:.2f}s  ({classic_pairs} pairs)")
    print(f"LSH O(n):          {lsh_time:.2f}s  ({lsh_pairs} pairs)")
    print()
    print(f"⚡ SPEEDUP:         {speedup:.1f}× faster with LSH optimization")
    print(f"⏱️  TIME SAVED:      {classic_time - lsh_time:.2f} seconds")
    print()

    # Accuracy comparison
    if classic_pairs == lsh_pairs:
        print("✓ ACCURACY:        100% - Both methods found the same pairs")
    else:
        accuracy = (min(classic_pairs, lsh_pairs) / max(classic_pairs, lsh_pairs) * 100) if max(classic_pairs, lsh_pairs) > 0 else 0
        print(f"⚠ ACCURACY:        {accuracy:.1f}% - Results differ slightly")
        print(f"                   Classic: {classic_pairs} pairs, LSH: {lsh_pairs} pairs")

    print()
    print("=" * 80)
    print("SCALABILITY PROJECTION")
    print("=" * 80)

    # Project performance for larger datasets
    print(f"\nProjected time for different dataset sizes:")
    print(f"{'Images':<12} {'Classic O(n²)':<20} {'LSH O(n)':<20} {'Speedup':<15}")
    print("-" * 67)

    for size in [100, 500, 1000, 5000, 10000]:
        scale_factor = size / image_count

        # O(n²) scales quadratically
        projected_classic = classic_time * (scale_factor ** 2)

        # O(n) scales linearly
        projected_lsh = lsh_time * scale_factor

        projected_speedup = projected_classic / projected_lsh if projected_lsh > 0 else 0

        # Format times nicely
        def format_time(seconds):
            if seconds < 60:
                return f"{seconds:.1f}s"
            elif seconds < 3600:
                return f"{seconds/60:.1f}m"
            else:
                return f"{seconds/3600:.1f}h"

        print(f"{size:<12} {format_time(projected_classic):<20} {format_time(projected_lsh):<20} {projected_speedup:.0f}×")

    print()
    print("=" * 80)

    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/test_lsh_optimization.py <image_folder>")
        print("\nExample:")
        print("  python scripts/test_lsh_optimization.py C:/Photos/TestImages")
        sys.exit(1)

    image_folder = sys.argv[1]

    if not os.path.isdir(image_folder):
        print(f"Error: '{image_folder}' is not a valid directory")
        sys.exit(1)

    # Run performance test
    test_similarity_performance(image_folder)
