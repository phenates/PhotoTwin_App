#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Frame Manager

Manages the lifecycle and display of application frames.
"""

import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class FrameManager:
    """
    Manages frame creation, visibility, and lifecycle.

    Responsibilities:
    - Register frame classes
    - Create and store frame instances
    - Show/hide frames (no destroy/recreate)
    - Track current active frame
    """

    def __init__(self, parent, controller):
        """
        Initialize the frame manager.

        Args:
            parent: Parent widget where frames will be placed
            controller: Application controller (PhotoTwinController)
        """
        self.parent = parent
        self.controller = controller
        self.frames = {}  # {name: frame_instance}
        self.frame_classes = {}  # {name: frame_class}
        self.current_frame_name = None

        # Create container for frames
        self.container = ttk.Frame(parent)
        self.container.grid(row=2, column=1, sticky='nsew',
                            padx=10, pady=(0, 5))
        self.container.columnconfigure(1, weight=1)
        self.container.rowconfigure(1, weight=1)

    def register_frame(self, name, frame_class):
        """
        Registers a frame class.

        Args:
            name: Unique name for the frame
            frame_class: Frame class to instantiate
        """
        self.frame_classes[name] = frame_class

    def create_all_frames(self):
        """
        Creates all registered frame instances.
        Frames are created but not displayed initially.
        """
        for name, frame_class in self.frame_classes.items():
            frame = frame_class(self.container, self.controller)
            frame.grid(row=1, column=1, sticky='nsew')
            frame.grid_remove()  # Hide by default
            self.frames[name] = frame

    def show_frame(self, frame_name):
        """
        Shows the specified frame and hides all others.

        Args:
            frame_name: Name of the frame to show

        Returns:
            bool: True if frame was shown, False if frame doesn't exist
        """
        if frame_name not in self.frames:
            return False

        # Hide all frames
        self.hide_all_frames()

        # Show requested frame
        frame = self.frames[frame_name]
        frame.grid()

        # Update current frame
        self.current_frame_name = frame_name

        # Call frame's on_show method if it exists
        if hasattr(frame, 'on_show'):
            frame.on_show()

        return True

    def hide_all_frames(self):
        """Hides all frames."""
        for frame in self.frames.values():
            frame.grid_remove()

    def get_frame(self, frame_name):
        """
        Gets a frame instance by name.

        Args:
            frame_name: Name of the frame

        Returns:
            Frame instance or None if not found
        """
        return self.frames.get(frame_name)

    def get_current_frame_name(self):
        """
        Returns the name of the currently displayed frame.

        Returns:
            str: Current frame name or None
        """
        return self.current_frame_name

    def get_current_frame(self):
        """
        Returns the currently displayed frame instance.

        Returns:
            Frame instance or None
        """
        if self.current_frame_name:
            return self.frames.get(self.current_frame_name)
        return None
