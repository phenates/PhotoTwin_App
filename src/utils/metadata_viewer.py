#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Metadata viewer for PhotoTwin Application

Displays comprehensive image metadata including file info, EXIF data,
camera settings, and location information.
"""

import os
from pathlib import Path
from datetime import datetime
from tkinter import Toplevel, ttk, BOTH, LEFT, RIGHT, X, Y
from typing import Dict, Any, Optional

from PIL import Image
import exifread

from .logger import logger
from .exceptions import ExifReadError
from src.utils.app_notifier import notifier


class MetadataViewer:
    """
    Display comprehensive image metadata in a dialog window.

    Supports:
    - File information (name, size, dates)
    - Image properties (dimensions, format, color mode)
    - Camera EXIF data (camera model, lens, exposure settings)
    - GPS location data (if available)
    """

    def __init__(self, parent, image_path: str):
        """
        Initialize metadata viewer dialog.

        Args:
            parent: Parent tkinter window
            image_path: Path to the image file
        """
        self.parent = parent
        self.image_path = image_path
        self.window = None

    def show(self):
        """Display the metadata viewer dialog."""
        try:
            # Gather all metadata
            metadata = self.get_metadata(self.image_path)

            # Create dialog window
            self._create_dialog(metadata)

        except Exception as e:
            notifier.error(f"Error displaying metadata", exception=e)
            from tkinter import messagebox
            messagebox.showerror(
                "Metadata Error",
                f"Could not read metadata from image:\n{e}"
            )

    def get_metadata(self, image_path: str) -> Dict[str, Dict[str, Any]]:
        """
        Get all metadata for an image.

        Args:
            image_path: Path to the image file

        Returns:
            Dictionary containing organized metadata sections
        """
        metadata = {
            'file': self._get_file_info(image_path),
            'image': self._get_image_info(image_path),
            'camera': self._get_camera_info(image_path),
            'exposure': self._get_exposure_info(image_path),
            'location': self._get_location_info(image_path)
        }
        return metadata

    def _get_file_info(self, image_path: str) -> Dict[str, str]:
        """Get file system information."""
        try:
            stat = os.stat(image_path)
            path = Path(image_path)

            return {
                'Name': path.name,
                'Path': str(path.parent),
                'Size': self._format_size(stat.st_size),
                'Created': self._format_datetime(stat.st_ctime),
                'Modified': self._format_datetime(stat.st_mtime),
                'Accessed': self._format_datetime(stat.st_atime)
            }
        except Exception as e:
            notifier.error(f"Error reading file info", exception=e)
            return {'Error': str(e)}

    def _get_image_info(self, image_path: str) -> Dict[str, str]:
        """Get image properties."""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                megapixels = (width * height) / 1_000_000

                return {
                    'Dimensions': f"{width} × {height} pixels",
                    'Megapixels': f"{megapixels:.2f} MP",
                    'Format': img.format or 'Unknown',
                    'Color Mode': img.mode,
                    'Has Alpha': 'Yes' if 'A' in img.mode else 'No',
                    'Animation': 'Yes' if hasattr(img, 'is_animated') and img.is_animated else 'No'
                }
        except Exception as e:
            notifier.error(f"Error reading image info", exception=e)
            return {'Error': str(e)}

    def _get_camera_info(self, image_path: str) -> Dict[str, str]:
        """Get camera EXIF data."""
        exif_data = self._read_exif(image_path)

        if exif_data is None:
            return {'Status': 'No EXIF data available'}

        camera_info = {}

        # Camera make and model
        make = exif_data.get('Image Make', exif_data.get('EXIF Make'))
        model = exif_data.get('Image Model', exif_data.get('EXIF Model'))

        if make:
            camera_info['Camera Make'] = str(make)
        if model:
            camera_info['Camera Model'] = str(model)

        # Lens information
        lens = exif_data.get('EXIF LensModel', exif_data.get('EXIF Lens'))
        if lens:
            camera_info['Lens'] = str(lens)

        # Software
        software = exif_data.get('Image Software', exif_data.get('EXIF Software'))
        if software:
            camera_info['Software'] = str(software)

        # Date taken
        date_original = exif_data.get('EXIF DateTimeOriginal')
        if date_original:
            camera_info['Date Taken'] = str(date_original)

        return camera_info if camera_info else {'Status': 'No camera information'}

    def _get_exposure_info(self, image_path: str) -> Dict[str, str]:
        """Get exposure settings from EXIF."""
        exif_data = self._read_exif(image_path)

        if exif_data is None:
            return {'Status': 'No EXIF data available'}

        exposure_info = {}

        # ISO
        iso = exif_data.get('EXIF ISOSpeedRatings')
        if iso:
            exposure_info['ISO'] = str(iso)

        # Aperture (F-number)
        fnumber = exif_data.get('EXIF FNumber')
        if fnumber:
            try:
                # FNumber is often a ratio
                if hasattr(fnumber, 'num') and hasattr(fnumber, 'den'):
                    f_value = fnumber.num / fnumber.den
                    exposure_info['Aperture'] = f"f/{f_value:.1f}"
                else:
                    exposure_info['Aperture'] = str(fnumber)
            except:
                exposure_info['Aperture'] = str(fnumber)

        # Shutter speed
        exposure_time = exif_data.get('EXIF ExposureTime')
        if exposure_time:
            try:
                if hasattr(exposure_time, 'num') and hasattr(exposure_time, 'den'):
                    if exposure_time.num == 1:
                        exposure_info['Shutter Speed'] = f"1/{exposure_time.den}s"
                    else:
                        speed = exposure_time.num / exposure_time.den
                        exposure_info['Shutter Speed'] = f"{speed:.2f}s"
                else:
                    exposure_info['Shutter Speed'] = str(exposure_time)
            except:
                exposure_info['Shutter Speed'] = str(exposure_time)

        # Focal length
        focal_length = exif_data.get('EXIF FocalLength')
        if focal_length:
            try:
                if hasattr(focal_length, 'num') and hasattr(focal_length, 'den'):
                    fl_value = focal_length.num / focal_length.den
                    exposure_info['Focal Length'] = f"{fl_value:.1f}mm"
                else:
                    exposure_info['Focal Length'] = str(focal_length)
            except:
                exposure_info['Focal Length'] = str(focal_length)

        # Exposure mode
        exposure_mode = exif_data.get('EXIF ExposureMode')
        if exposure_mode:
            exposure_info['Exposure Mode'] = str(exposure_mode)

        # White balance
        white_balance = exif_data.get('EXIF WhiteBalance')
        if white_balance:
            exposure_info['White Balance'] = str(white_balance)

        # Flash
        flash = exif_data.get('EXIF Flash')
        if flash:
            exposure_info['Flash'] = str(flash)

        return exposure_info if exposure_info else {'Status': 'No exposure information'}

    def _get_location_info(self, image_path: str) -> Dict[str, str]:
        """Get GPS location data from EXIF."""
        exif_data = self._read_exif(image_path)

        if exif_data is None:
            return {'Status': 'No EXIF data available'}

        location_info = {}

        # GPS Latitude
        gps_lat = exif_data.get('GPS GPSLatitude')
        gps_lat_ref = exif_data.get('GPS GPSLatitudeRef')
        if gps_lat and gps_lat_ref:
            location_info['Latitude'] = f"{gps_lat} {gps_lat_ref}"

        # GPS Longitude
        gps_lon = exif_data.get('GPS GPSLongitude')
        gps_lon_ref = exif_data.get('GPS GPSLongitudeRef')
        if gps_lon and gps_lon_ref:
            location_info['Longitude'] = f"{gps_lon} {gps_lon_ref}"

        # GPS Altitude
        gps_alt = exif_data.get('GPS GPSAltitude')
        if gps_alt:
            location_info['Altitude'] = str(gps_alt)

        # GPS Date/Time
        gps_date = exif_data.get('GPS GPSDate')
        gps_time = exif_data.get('GPS GPSTimeStamp')
        if gps_date or gps_time:
            location_info['GPS Timestamp'] = f"{gps_date or ''} {gps_time or ''}".strip()

        return location_info if location_info else {'Status': 'No GPS data'}

    def _read_exif(self, image_path: str) -> Optional[Dict]:
        """
        Read EXIF data from image using exifread.

        Args:
            image_path: Path to image file

        Returns:
            Dictionary of EXIF tags or None if failed
        """
        try:
            with open(image_path, 'rb') as f:
                tags = exifread.process_file(f, details=True)
                return tags if tags else None
        except Exception as e:
            notifier.debug(f"Could not read EXIF data: {e}")
            return None

    def _create_dialog(self, metadata: Dict[str, Dict[str, Any]]):
        """
        Create and display the metadata dialog.

        Args:
            metadata: Dictionary containing all metadata sections
        """
        self.window = Toplevel(self.parent)
        self.window.title(f"Metadata - {os.path.basename(self.image_path)}")
        self.window.geometry("600x500")

        # Make dialog modal
        self.window.transient(self.parent)
        self.window.grab_set()

        # Create notebook (tabbed interface)
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Create a tab for each metadata section
        sections = [
            ('File Info', metadata['file']),
            ('Image Properties', metadata['image']),
            ('Camera', metadata['camera']),
            ('Exposure', metadata['exposure']),
            ('Location (GPS)', metadata['location'])
        ]

        for title, data in sections:
            frame = self._create_metadata_frame(notebook, data)
            notebook.add(frame, text=title)

        # Close button
        button_frame = ttk.Frame(self.window)
        button_frame.pack(fill=X, padx=10, pady=(0, 10))

        ttk.Button(
            button_frame,
            text="Close",
            command=self.window.destroy
        ).pack(side=RIGHT)

        # Center the dialog
        self.window.update_idletasks()
        self._center_dialog()

    def _create_metadata_frame(self, parent, data: Dict[str, Any]) -> ttk.Frame:
        """
        Create a frame displaying metadata key-value pairs.

        Args:
            parent: Parent widget
            data: Dictionary of metadata

        Returns:
            Frame containing the metadata display
        """
        frame = ttk.Frame(parent)

        # Create scrollable text widget
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Scrollbar
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Text widget for displaying metadata
        from tkinter import Text, END
        text = Text(
            text_frame,
            wrap='word',
            yscrollcommand=scrollbar.set,
            font=('Courier', 10),
            state='normal'
        )
        text.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.config(command=text.yview)

        # Populate with data
        max_key_len = max(len(key) for key in data.keys()) if data else 0

        for key, value in data.items():
            # Format as aligned key-value pairs
            line = f"{key:<{max_key_len}} : {value}\n"
            text.insert(END, line)

        text.config(state='disabled')  # Make read-only

        return frame

    def _center_dialog(self):
        """Center the dialog window on the parent."""
        self.window.update_idletasks()

        # Get window dimensions
        window_width = self.window.winfo_width()
        window_height = self.window.winfo_height()

        # Get parent position and dimensions
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()

        # Calculate center position
        x = parent_x + (parent_width - window_width) // 2
        y = parent_y + (parent_height - window_height) // 2

        self.window.geometry(f"+{x}+{y}")

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """
        Format file size in human-readable format.

        Args:
            size_bytes: Size in bytes

        Returns:
            Formatted size string (e.g., "1.5 MB")
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    @staticmethod
    def _format_datetime(timestamp: float) -> str:
        """
        Format timestamp to readable datetime string.

        Args:
            timestamp: Unix timestamp

        Returns:
            Formatted datetime string
        """
        try:
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        except:
            return 'Unknown'
