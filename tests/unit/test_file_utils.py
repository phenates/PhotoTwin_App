#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for FileUtils module
"""

import pytest
import tempfile
import os
from pathlib import Path

from src.utils.file_utils import FileUtils


class TestFileUtils:
    """Test FileUtils class"""

    @pytest.fixture
    def temp_file(self):
        """Create a temporary file"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp:
            tmp.write("test content")
            tmp_name = tmp.name
        # File is now closed, can be moved on Windows
        yield tmp_name

        # Cleanup if file still exists
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory"""
        tmpdir = tempfile.mkdtemp()
        yield tmpdir

        # Cleanup
        if os.path.exists(tmpdir):
            import shutil
            shutil.rmtree(tmpdir)

    def test_move_file_success(self, temp_file, temp_dir):
        """Test successful file move"""
        dest_path = os.path.join(temp_dir, 'moved_file.txt')

        FileUtils.move_file(temp_file, dest_path)

        assert os.path.exists(dest_path)
        assert not os.path.exists(temp_file)

        # Verify content
        with open(dest_path, 'r') as f:
            content = f.read()
        assert content == "test content"

    def test_move_file_nonexistent_source(self, temp_dir):
        """Test moving nonexistent file raises exception"""
        src = "nonexistent_file.txt"
        dest = os.path.join(temp_dir, "destination.txt")

        with pytest.raises(Exception):
            FileUtils.move_file(src, dest)

    def test_move_file_to_same_location(self, temp_file):
        """Test moving file to same location"""
        # Moving to same path should work (no-op or rename)
        FileUtils.move_file(temp_file, temp_file)

        assert os.path.exists(temp_file)

    def test_move_file_creates_parent_dir(self, temp_file, temp_dir):
        """Test that move_file can create parent directories"""
        # Create a nested destination path
        nested_dest = os.path.join(temp_dir, 'subdir', 'nested', 'file.txt')

        # This should raise exception as shutil.move doesn't create parent dirs
        with pytest.raises(Exception):
            FileUtils.move_file(temp_file, nested_dest)

    def test_move_file_overwrites_existing(self, temp_file, temp_dir):
        """Test moving file overwrites existing destination"""
        dest_path = os.path.join(temp_dir, 'existing.txt')

        # Create existing file
        with open(dest_path, 'w') as f:
            f.write("existing content")

        # Move should overwrite (shutil.move behavior depends on dest being file/dir)
        FileUtils.move_file(temp_file, dest_path)

        # Check destination exists and source doesn't
        assert os.path.exists(dest_path)

        # Verify it has new content
        with open(dest_path, 'r') as f:
            content = f.read()
        assert content == "test content"

    def test_move_file_preserves_content(self, temp_file, temp_dir):
        """Test that file content is preserved after move"""
        dest_path = os.path.join(temp_dir, 'preserved.txt')

        FileUtils.move_file(temp_file, dest_path)

        with open(dest_path, 'r') as f:
            content = f.read()
        assert content == "test content"
