#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Performance Benchmark for PhotoTwin Hash Calculation

Tests hash calculation performance with different approaches:
1. Current implementation (multiprocessing Pool)
2. Direct sequential calculation (baseline)
3. Thread-based calculation
"""

import os
import sys
import time
from pathlib import Path
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import imagehash

# Fix encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Import from app
from src.core.similarity_analysis_hash_processor import SimilarityAnalysisHashProcessor
from src.config.constants import SUPPORTED_IMAGE_FORMATS


class PerformanceBenchmark:
    """Benchmark hash calculation performance"""

    def __init__(self, test_folder: str):
        """
        Initialize benchmark

        Args:
            test_folder: Path to folder containing test images
        """
        self.test_folder = test_folder
        self.image_hash_processor = SimilarityAnalysisHashProcessor()
        self.image_paths = self._retrieve_image_file_paths()

    def _retrieve_image_file_paths(self):
        """Get all image paths from test folder"""
        if not os.path.exists(self.test_folder):
            print(f"❌ Error: Test folder not found: {self.test_folder}")
            return []

        paths = [
            os.path.join(self.test_folder, f)
            for f in os.listdir(self.test_folder)
            if f.lower().endswith(SUPPORTED_IMAGE_FORMATS)
        ]

        print(f"📁 Test folder: {self.test_folder}")
        print(f"📸 Found {len(paths)} images")
        print()

        return paths

    def benchmark_current_implementation(self, hash_size=8):
        """
        Benchmark current implementation (multiprocessing Pool)

        Args:
            hash_size: Hash resolution size

        Returns:
            tuple: (duration_seconds, hashes_dict)
        """
        print("🔄 Test 1: Current Implementation (multiprocessing.Pool)")
        print("-" * 60)

        start_time = time.perf_counter()

        hashes = self.image_hash_processor.parallel_process_image_hashes(
            self.image_paths,
            hash_size
        )

        duration = time.perf_counter() - start_time

        print(f"✅ Completed in {duration:.3f} seconds")
        print(f"📊 Speed: {len(self.image_paths) / duration:.2f} images/sec")
        print()

        return duration, hashes

    def benchmark_sequential(self, hash_size=8):
        """
        Benchmark sequential processing (baseline)

        Args:
            hash_size: Hash resolution size

        Returns:
            tuple: (duration_seconds, hashes_dict)
        """
        print("🔄 Test 2: Sequential Processing (baseline)")
        print("-" * 60)

        start_time = time.perf_counter()

        hashes = {}
        for path in self.image_paths:
            result = self.image_hash_processor.compute_image_hash(path, hash_size)
            hashes[result[0]] = result[1]

        duration = time.perf_counter() - start_time

        print(f"✅ Completed in {duration:.3f} seconds")
        print(f"📊 Speed: {len(self.image_paths) / duration:.2f} images/sec")
        print()

        return duration, hashes

    def benchmark_threadpool(self, hash_size=8, max_workers=None):
        """
        Benchmark ThreadPoolExecutor

        Args:
            hash_size: Hash resolution size
            max_workers: Number of threads (None = auto)

        Returns:
            tuple: (duration_seconds, hashes_dict)
        """
        print(f"🔄 Test 3: ThreadPoolExecutor (workers={max_workers or 'auto'})")
        print("-" * 60)

        start_time = time.perf_counter()

        hashes = {}
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            results = executor.map(
                lambda path: self.image_hash_processor.compute_image_hash(path, hash_size),
                self.image_paths
            )
            for path, hash_val in results:
                hashes[path] = hash_val

        duration = time.perf_counter() - start_time

        print(f"✅ Completed in {duration:.3f} seconds")
        print(f"📊 Speed: {len(self.image_paths) / duration:.2f} images/sec")
        print()

        return duration, hashes

    def benchmark_process_pool_manual(self, hash_size=8, workers=None):
        """
        Benchmark manual Process Pool (to isolate the Pool overhead)

        Args:
            hash_size: Hash resolution size
            workers: Number of processes (None = auto)

        Returns:
            tuple: (duration_seconds, hashes_dict)
        """
        print(f"🔄 Test 4: Manual Process Pool (workers={workers or 'auto'})")
        print("-" * 60)

        start_time = time.perf_counter()

        with Pool(processes=workers) as pool:
            results = pool.starmap(
                SimilarityAnalysisHashProcessor.compute_image_hash,
                [(path, hash_size) for path in self.image_paths]
            )

        hashes = dict(results)
        duration = time.perf_counter() - start_time

        print(f"✅ Completed in {duration:.3f} seconds")
        print(f"📊 Speed: {len(self.image_paths) / duration:.2f} images/sec")
        print()

        return duration, hashes

    def run_all_benchmarks(self, hash_size=8):
        """
        Run all benchmarks and compare results

        Args:
            hash_size: Hash resolution size
        """
        if not self.image_paths:
            print("❌ No images found. Aborting benchmark.")
            return

        print("=" * 60)
        print("🏁 PhotoTwin Hash Calculation Performance Benchmark")
        print("=" * 60)
        print()

        results = {}

        # Test 1: Current implementation
        try:
            duration, _ = self.benchmark_current_implementation(hash_size)
            results['Current (Pool)'] = duration
        except Exception as e:
            print(f"❌ Test 1 failed: {e}\n")
            results['Current (Pool)'] = None

        # Test 2: Sequential (baseline)
        try:
            duration, _ = self.benchmark_sequential(hash_size)
            results['Sequential'] = duration
        except Exception as e:
            print(f"❌ Test 2 failed: {e}\n")
            results['Sequential'] = None

        # Test 3: ThreadPool
        try:
            duration, _ = self.benchmark_threadpool(hash_size)
            results['ThreadPool'] = duration
        except Exception as e:
            print(f"❌ Test 3 failed: {e}\n")
            results['ThreadPool'] = None

        # Test 4: Manual Process Pool
        try:
            duration, _ = self.benchmark_process_pool_manual(hash_size)
            results['Manual Pool'] = duration
        except Exception as e:
            print(f"❌ Test 4 failed: {e}\n")
            results['Manual Pool'] = None

        # Summary
        print("=" * 60)
        print("📊 RESULTS SUMMARY")
        print("=" * 60)
        print()

        # Sort by duration
        sorted_results = sorted(
            [(k, v) for k, v in results.items() if v is not None],
            key=lambda x: x[1]
        )

        if sorted_results:
            fastest_name, fastest_time = sorted_results[0]

            print(f"{'Method':<20} {'Time (s)':<12} {'Speed':<15} {'vs Fastest'}")
            print("-" * 60)

            for method, duration in sorted_results:
                speed = len(self.image_paths) / duration
                ratio = duration / fastest_time
                marker = "🏆" if method == fastest_name else "  "

                print(
                    f"{marker} {method:<18} {duration:>8.3f}s    "
                    f"{speed:>6.2f} img/s    {ratio:>5.2f}x"
                )

            print()
            print(f"🏆 Fastest: {fastest_name} ({fastest_time:.3f}s)")

            # Show speedup
            if 'Sequential' in dict(results) and results['Sequential']:
                baseline = results['Sequential']
                speedup = baseline / fastest_time
                print(f"⚡ Speedup vs Sequential: {speedup:.2f}x faster")
        else:
            print("❌ No successful tests")

        print()
        print("=" * 60)


def main():
    """Main benchmark execution"""
    import sys

    # Default test folder
    default_folder = "tests/fixtures/images"

    # Check command line args
    if len(sys.argv) > 1:
        test_folder = sys.argv[1]
    else:
        test_folder = default_folder

    # Run benchmark
    benchmark = PerformanceBenchmark(test_folder)
    benchmark.run_all_benchmarks(hash_size=8)

    print("\n💡 Tips:")
    print("  - Run with: python benchmark_hash.py [folder_path]")
    print("  - For accurate results, close other applications")
    print("  - Run multiple times and average the results")


if __name__ == "__main__":
    main()
