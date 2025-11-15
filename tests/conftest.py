#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared pytest fixtures for PhotoTwin tests
"""

import pytest
import tempfile
import os
from pathlib import Path
from PIL import Image


@pytest.fixture
def temp_dir():
    """Create a temporary directory that's cleaned up after test"""
    tmpdir = tempfile.mkdtemp()
    yield tmpdir

    # Cleanup
    if os.path.exists(tmpdir):
        import shutil
        shutil.rmtree(tmpdir)


@pytest.fixture
def sample_red_image():
    """Create a temporary red test image (100x100)"""
    img = Image.new('RGB', (100, 100), color='red')
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
        img.save(tmp.name, 'JPEG')
        yield tmp.name

    # Cleanup
    if os.path.exists(tmp.name):
        os.unlink(tmp.name)


@pytest.fixture
def sample_blue_image():
    """Create a temporary blue test image (100x100)"""
    img = Image.new('RGB', (100, 100), color='blue')
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
        img.save(tmp.name, 'JPEG')
        yield tmp.name

    # Cleanup
    if os.path.exists(tmp.name):
        os.unlink(tmp.name)


@pytest.fixture
def sample_large_image():
    """Create a temporary larger test image (200x200)"""
    img = Image.new('RGB', (200, 200), color='green')
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
        img.save(tmp.name, 'JPEG')
        yield tmp.name

    # Cleanup
    if os.path.exists(tmp.name):
        os.unlink(tmp.name)


@pytest.fixture
def test_image_folder(temp_dir, sample_red_image, sample_blue_image):
    """Create a test folder with sample images"""
    # Copy test images to temp folder
    import shutil

    red_dest = os.path.join(temp_dir, 'red_image.jpg')
    blue_dest = os.path.join(temp_dir, 'blue_image.jpg')

    shutil.copy(sample_red_image, red_dest)
    shutil.copy(sample_blue_image, blue_dest)

    yield temp_dir
