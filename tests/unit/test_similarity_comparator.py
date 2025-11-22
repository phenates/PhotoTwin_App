#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for SimilarityAnalysisComparator module
"""

import pytest
import imagehash
from PIL import Image
import tempfile

from src.core.similarity_analysis_comparator import SimilarityAnalysisComparator


class TestSimilarityAnalysisComparator:
    """Test SimilarityAnalysisComparator class"""

    @pytest.fixture
    def sample_hashes(self):
        """Create sample image hashes for testing"""
        # Create two simple images
        img1 = Image.new('RGB', (100, 100), color='red')
        img2 = Image.new('RGB', (100, 100), color='blue')

        # Calculate hashes
        hash1 = imagehash.phash(img1)
        hash2 = imagehash.phash(img2)

        return {
            'image1.jpg': hash1,
            'image2.jpg': hash2,
            'image1_copy.jpg': hash1  # Identical to image1
        }

    def test_determine_similarity_score_identical(self):
        """Test similarity score for identical hashes"""
        img = Image.new('RGB', (100, 100), color='red')
        hash1 = imagehash.phash(img)

        score = SimilarityAnalysisComparator.determine_similarity_score(hash1, hash1)

        assert score == 100.0  # Identical hashes = 100%

    def test_determine_similarity_score_different(self):
        """Test similarity score for different hashes"""
        img1 = Image.new('RGB', (100, 100), color='red')
        img2 = Image.new('RGB', (100, 100), color='blue')

        hash1 = imagehash.phash(img1)
        hash2 = imagehash.phash(img2)

        score = SimilarityAnalysisComparator.determine_similarity_score(hash1, hash2)

        # Just verify it's a valid percentage
        assert 0.0 <= score <= 100.0

    def test_comparator_initialization(self, sample_hashes):
        """Test comparator initialization"""
        comparator = SimilarityAnalysisComparator(
            hashes=sample_hashes,
            threshold=85.0,
            use_kdtree_optimization=False
        )

        assert comparator.hashes == sample_hashes
        assert comparator.threshold == 85.0
        assert comparator.use_kdtree_optimization is False
        assert comparator.similar_pairs_found == []

    def test_comparator_classic_mode(self, sample_hashes):
        """Test classic O(n²) comparison mode"""
        comparator = SimilarityAnalysisComparator(
            hashes=sample_hashes,
            threshold=85.0,
            use_kdtree_optimization=False
        )

        # Run classic analysis
        comparator._analyze_classic()

        # Should find at least 1 pair (image1 and image1_copy are identical)
        assert len(comparator.similar_pairs_found) >= 1

        # Verify pair format
        for pair in comparator.similar_pairs_found:
            assert len(pair) == 3  # (file1, file2, similarity_score)
            assert isinstance(pair[2], float)
            assert 0.0 <= pair[2] <= 100.0

    def test_comparator_kdtree_mode(self, sample_hashes):
        """Test K-d Tree O(n log n) comparison mode"""
        comparator = SimilarityAnalysisComparator(
            hashes=sample_hashes,
            threshold=85.0,
            use_kdtree_optimization=True
        )

        # Run K-d Tree analysis
        comparator._analyze_kdtree()

        # Should find at least 1 pair (image1 and image1_copy are identical)
        assert len(comparator.similar_pairs_found) >= 1

        # Verify pair format
        for pair in comparator.similar_pairs_found:
            assert len(pair) == 3  # (file1, file2, similarity_score)
            assert isinstance(pair[2], float)
            assert 0.0 <= pair[2] <= 100.0
