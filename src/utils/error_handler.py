#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Error handling utilities for PhotoTwin Application

This module provides centralized error handling with user-friendly messages
and comprehensive logging.
"""

from tkinter import messagebox
from typing import Optional
from .logger import logger
from .exceptions import PhotoTwinError


class ErrorHandler:
    """
    Centralized error handling with logging and user feedback.
    """

    @staticmethod
    def show_error(
        context: str,
        error: Exception,
        details: str = "",
        log_traceback: bool = True
    ):
        """
        Display error message to user and log it.

        Args:
            context (str): Context description (e.g., "Image processing failed")
            error (Exception): The exception that occurred
            details (str): Additional details to show to user
            log_traceback (bool): Whether to log full traceback
        """
        # Build user message
        message = f"{context}"
        if details:
            message += f"\n\n{details}"
        message += f"\n\nError: {str(error)}"

        # Log the error
        if log_traceback:
            logger.error(f"{context}: {error}", exc_info=True)
        else:
            logger.error(f"{context}: {error}")

        # Show to user
        try:
            messagebox.showerror("Error", message)
        except Exception as e:
            # Fallback if messagebox fails (e.g., no display)
            logger.error(f"Failed to show error dialog: {e}")
            print(f"ERROR: {message}")

    @staticmethod
    def show_warning(message: str, log: bool = True):
        """
        Display warning message to user and optionally log it.

        Args:
            message (str): Warning message
            log (bool): Whether to log the warning
        """
        if log:
            logger.warning(message)

        try:
            messagebox.showwarning("Warning", message)
        except Exception as e:
            logger.error(f"Failed to show warning dialog: {e}")
            print(f"WARNING: {message}")

    @staticmethod
    def show_info(message: str, log: bool = False):
        """
        Display informational message to user.

        Args:
            message (str): Info message
            log (bool): Whether to log the message
        """
        if log:
            logger.info(message)

        try:
            messagebox.showinfo("Information", message)
        except Exception as e:
            logger.error(f"Failed to show info dialog: {e}")
            print(f"INFO: {message}")

    @staticmethod
    def log_error(error: Exception, context: str = "", exc_info: bool = True):
        """
        Log error without showing to user.

        Args:
            error (Exception): The exception to log
            context (str): Context description
            exc_info (bool): Whether to include traceback
        """
        message = f"{context}: {error}" if context else str(error)
        logger.error(message, exc_info=exc_info)

    @staticmethod
    def handle_exception(
        error: Exception,
        context: str,
        user_message: Optional[str] = None,
        show_to_user: bool = True,
        reraise: bool = False
    ):
        """
        Comprehensive exception handling with logging and optional user feedback.

        Args:
            error (Exception): The exception to handle
            context (str): Context where error occurred
            user_message (str): Custom message to show user (None = auto-generate)
            show_to_user (bool): Whether to show dialog to user
            reraise (bool): Whether to re-raise the exception after handling

        Raises:
            Exception: Re-raises the original exception if reraise=True
        """
        # Log the error
        logger.error(f"{context}: {error}", exc_info=True)

        # Show to user if requested
        if show_to_user:
            if user_message is None:
                user_message = ErrorHandler._generate_user_message(error, context)

            try:
                messagebox.showerror("Error", user_message)
            except Exception as e:
                logger.error(f"Failed to show error dialog: {e}")
                print(f"ERROR: {user_message}")

        # Re-raise if requested
        if reraise:
            raise

    @staticmethod
    def _generate_user_message(error: Exception, context: str) -> str:
        """
        Generate user-friendly error message based on exception type.

        Args:
            error (Exception): The exception
            context (str): Context description

        Returns:
            str: User-friendly error message
        """
        # Custom messages for known exception types
        if isinstance(error, FileNotFoundError):
            return f"{context}\n\nThe file or folder could not be found.\n\nDetails: {error}"
        elif isinstance(error, PermissionError):
            return f"{context}\n\nPermission denied. Please check file/folder permissions.\n\nDetails: {error}"
        elif isinstance(error, OSError):
            return f"{context}\n\nAn operating system error occurred.\n\nDetails: {error}"
        elif isinstance(error, PhotoTwinError):
            return f"{context}\n\n{error}"
        else:
            return f"{context}\n\nAn unexpected error occurred.\n\nError: {error}"
