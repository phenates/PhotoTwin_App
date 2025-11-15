#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Custom exceptions for PhotoTwin Application

This module defines application-specific exceptions for better error handling
and debugging.
"""


class PhotoTwinError(Exception):
    """Base exception for all PhotoTwin errors"""
    pass


class ImageProcessingError(PhotoTwinError):
    """Raised when image processing operations fail"""
    pass


class ImageHashError(ImageProcessingError):
    """Raised when hash calculation fails"""
    pass


class FileOperationError(PhotoTwinError):
    """Raised when file operations (move, copy, delete) fail"""
    pass


class ExifReadError(PhotoTwinError):
    """Raised when EXIF data cannot be read"""
    pass


class ConfigurationError(PhotoTwinError):
    """Raised when configuration is invalid or missing"""
    pass


class ValidationError(PhotoTwinError):
    """Raised when input validation fails"""
    pass
