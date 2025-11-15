#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for MetadataViewer

Tests the metadata extraction and display functionality.
"""

import pytest
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from tkinter import Tk

from src.utils.metadata_viewer import MetadataViewer


@pytest.fixture
def sample_image_path():
    """Fixture providing path to a sample test image."""
    # Use a test image from fixtures
    test_image = Path("tests/fixtures/images/sample1.jpg")
    if test_image.exists():
        return str(test_image)
    # If test image doesn't exist, skip tests
    pytest.skip("Test image not available")


@pytest.fixture
def mock_parent():
    """Fixture providing a mock parent window."""
    return Mock(spec=Tk)


class TestMetadataViewer:
    """Test suite for MetadataViewer class."""

    def test_init(self, mock_parent, sample_image_path):
        """Test MetadataViewer initialization."""
        viewer = MetadataViewer(mock_parent, sample_image_path)

        assert viewer.parent == mock_parent
        assert viewer.image_path == sample_image_path
        assert viewer.window is None

    def test_get_file_info(self, mock_parent, sample_image_path):
        """Test file information extraction."""
        viewer = MetadataViewer(mock_parent, sample_image_path)
        file_info = viewer._get_file_info(sample_image_path)

        # Check that file info contains expected keys
        assert 'Name' in file_info
        assert 'Path' in file_info
        assert 'Size' in file_info
        assert 'Created' in file_info
        assert 'Modified' in file_info
        assert 'Accessed' in file_info

        # Check that name matches filename
        assert file_info['Name'] == os.path.basename(sample_image_path)

    def test_get_file_info_nonexistent(self, mock_parent):
        """Test file info extraction with non-existent file."""
        viewer = MetadataViewer(mock_parent, "nonexistent.jpg")
        file_info = viewer._get_file_info("nonexistent.jpg")

        # Should return error dict
        assert 'Error' in file_info

    def test_get_image_info(self, mock_parent, sample_image_path):
        """Test image properties extraction."""
        viewer = MetadataViewer(mock_parent, sample_image_path)
        image_info = viewer._get_image_info(sample_image_path)

        # Check that image info contains expected keys
        assert 'Dimensions' in image_info
        assert 'Megapixels' in image_info
        assert 'Format' in image_info
        assert 'Color Mode' in image_info

        # Check format is reasonable
        assert 'pixels' in image_info['Dimensions']
        assert 'MP' in image_info['Megapixels']

    def test_get_metadata_complete(self, mock_parent, sample_image_path):
        """Test complete metadata extraction."""
        viewer = MetadataViewer(mock_parent, sample_image_path)
        metadata = viewer.get_metadata(sample_image_path)

        # Check all sections present
        assert 'file' in metadata
        assert 'image' in metadata
        assert 'camera' in metadata
        assert 'exposure' in metadata
        assert 'location' in metadata

        # Each section should be a dict
        assert isinstance(metadata['file'], dict)
        assert isinstance(metadata['image'], dict)
        assert isinstance(metadata['camera'], dict)
        assert isinstance(metadata['exposure'], dict)
        assert isinstance(metadata['location'], dict)

    def test_format_size(self, mock_parent):
        """Test file size formatting."""
        viewer = MetadataViewer(mock_parent, "dummy.jpg")

        assert viewer._format_size(500) == "500.0 B"
        assert viewer._format_size(1500) == "1.5 KB"
        assert viewer._format_size(1500000) == "1.4 MB"
        assert viewer._format_size(1500000000) == "1.4 GB"

    def test_format_datetime(self, mock_parent):
        """Test datetime formatting."""
        viewer = MetadataViewer(mock_parent, "dummy.jpg")

        # Test with a known timestamp (2024-01-15 12:00:00)
        timestamp = 1705320000.0
        formatted = viewer._format_datetime(timestamp)

        # Check format is correct (YYYY-MM-DD HH:MM:SS)
        assert len(formatted) == 19
        assert formatted[4] == '-'
        assert formatted[7] == '-'
        assert formatted[10] == ' '
        assert formatted[13] == ':'
        assert formatted[16] == ':'

    def test_read_exif_with_exif_data(self, mock_parent, sample_image_path):
        """Test EXIF reading with image that has EXIF data."""
        viewer = MetadataViewer(mock_parent, sample_image_path)
        exif_data = viewer._read_exif(sample_image_path)

        # Result should be dict or None
        assert exif_data is None or isinstance(exif_data, dict)

    def test_read_exif_nonexistent_file(self, mock_parent):
        """Test EXIF reading with non-existent file."""
        viewer = MetadataViewer(mock_parent, "nonexistent.jpg")
        exif_data = viewer._read_exif("nonexistent.jpg")

        # Should return None for non-existent file
        assert exif_data is None

    @patch('src.utils.metadata_viewer.Toplevel')
    def test_show_creates_dialog(self, mock_toplevel, mock_parent, sample_image_path):
        """Test that show() creates a dialog window."""
        viewer = MetadataViewer(mock_parent, sample_image_path)

        # Mock the dialog creation
        mock_window = MagicMock()
        mock_toplevel.return_value = mock_window

        viewer.show()

        # Verify Toplevel was called to create dialog
        mock_toplevel.assert_called_once_with(mock_parent)

    def test_get_camera_info_no_exif(self, mock_parent):
        """Test camera info extraction when no EXIF data available."""
        viewer = MetadataViewer(mock_parent, "dummy.jpg")

        # Mock _read_exif to return None
        with patch.object(viewer, '_read_exif', return_value=None):
            camera_info = viewer._get_camera_info("dummy.jpg")

            assert 'Status' in camera_info
            assert 'No EXIF data' in camera_info['Status']

    def test_get_exposure_info_no_exif(self, mock_parent):
        """Test exposure info extraction when no EXIF data available."""
        viewer = MetadataViewer(mock_parent, "dummy.jpg")

        # Mock _read_exif to return None
        with patch.object(viewer, '_read_exif', return_value=None):
            exposure_info = viewer._get_exposure_info("dummy.jpg")

            assert 'Status' in exposure_info
            assert 'No EXIF data' in exposure_info['Status']

    def test_get_location_info_no_gps(self, mock_parent):
        """Test location info extraction when no GPS data available."""
        viewer = MetadataViewer(mock_parent, "dummy.jpg")

        # Test with None EXIF data
        with patch.object(viewer, '_read_exif', return_value=None):
            location_info = viewer._get_location_info("dummy.jpg")
            assert 'Status' in location_info
            assert 'No EXIF data' in location_info['Status']

        # Test with empty EXIF data (no GPS tags)
        with patch.object(viewer, '_read_exif', return_value={}):
            location_info = viewer._get_location_info("dummy.jpg")
            assert 'Status' in location_info
            assert 'No GPS data' in location_info['Status']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
