# UI Sections - Reusable Components

This directory contains reusable UI components for the PhotoTwin application.

## 📦 Available Components

### FolderSelectionSection

A reusable folder selection component with recursive statistics display.

**Features:**
- Folder selection button with file dialog
- Path display with icon
- Recursive folder statistics (subfolders count, images count)
- Automatic archive folder exclusion
- Callback support for custom actions

**Usage Example:**

```python
from src.ui.sections import FolderSelectionSection

class MyFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.app_controller = controller

        # Create folder selection section
        self.folder_section = FolderSelectionSection(
            parent=controls_frame,
            app_controller=self.app_controller,
            on_folder_selected=self._on_folder_selected,  # Optional callback
            process_controller=self.process_controller    # Optional (for optimized stats)
        )
        self.folder_section.create(row=1, column=1)

    def _on_folder_selected(self, folder_path):
        """Called when a folder is selected."""
        print(f"Folder selected: {folder_path}")
        # Enable buttons, update UI, etc.

    def on_show(self):
        """Called when the frame is displayed."""
        if self.folder_section:
            self.folder_section.restore_folder_display()
```

**Parameters:**
- `parent` (ttk.Frame): Parent widget
- `app_controller`: Main application controller (must have `image_folder` attribute)
- `on_folder_selected` (callable, optional): Callback function called after folder selection
- `process_controller` (optional): Process controller for optimized stats calculation

**Methods:**
- `create(row, column)`: Create and display the section at grid position
- `update_stats()`: Recalculate and display folder statistics
- `restore_folder_display()`: Restore display if folder already selected
- `get_selected_folder()`: Get currently selected folder path

## 🎨 Design Principles

1. **Single Responsibility**: Each component handles one specific UI feature
2. **Reusability**: Components can be used across multiple frames
3. **Flexibility**: Optional callbacks and parameters for customization
4. **Consistency**: Uniform appearance across the application

## 🔧 Creating New Components

When creating a new reusable component:

1. Create a new file in `src/ui/sections/`
2. Follow the class structure pattern:
   ```python
   class MyComponent:
       def __init__(self, parent, app_controller, **kwargs):
           self.parent = parent
           self.app_controller = app_controller
           # Store widgets as instance attributes

       def create(self, row, column):
           """Create and display the component."""
           # Build UI here
           return self.main_widget
   ```
3. Add import to `__init__.py`
4. Document in this README

## 📝 Used By

**FolderSelectionSection** is currently used by:
- `src/ui/frames/similarity_frame.py`
- `src/ui/frames/rename_frame.py`
