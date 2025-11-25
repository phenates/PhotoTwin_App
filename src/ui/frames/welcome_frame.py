#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Welcome Frame

Dashboard and help/description frame for the PhotoTwin application.
"""

import os
import platform
import tkinter as tk

import markdown
import ttkbootstrap as ttk
from tkinterweb import HtmlFrame
from ttkbootstrap.constants import *

from src.config.constants import VERSION


class WelcomeFrame(ttk.Frame):
    """
    Welcome frame with dashboard and help sections.

    Responsibilities:
    - Display application dashboard
    - Show help and feature descriptions
    - Provide quick access to main features
    """

    def __init__(self, parent, controller):
        """
        Initialize the welcome frame.

        Args:
            parent: Parent widget
            controller: Application controller
        """
        super().__init__(parent)
        self.controller = controller

        # Font size for classic tkinter widget not configured via style
        self.font_size = controller.settings.font_size

        # Configure grid and padding
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=0)  # Dashboard: fixed
        self.rowconfigure(2, weight=1)  # Help: expandable
        self.configure(padding=20)

        self._setup_ui()

    def _setup_ui(self):
        """Sets up the UI components."""
        # Row 1: Dashboard section
        self._setup_dashboard_section(self)

        # Row 2: Help section
        self._setup_help_section(self)

    def _setup_dashboard_section(self, parent):
        """
        Creates the dashboard section.

        Args:
            parent: Parent widget
        """
        dashboard_frame = ttk.Labelframe(
            parent,
            text=" 📊 Dashboard ",
            padding=15
        )
        dashboard_frame.grid(row=1, column=1, sticky='ew', pady=(0, 10))
        dashboard_frame.columnconfigure(1, weight=1)
        dashboard_frame.columnconfigure(2, weight=1)
        dashboard_frame.columnconfigure(3, weight=1)

        # Welcome title with icon
        try:
            self.icon = tk.PhotoImage(
                file="assets/icons/PhotoTwin_logo-icon-64.png")
            title_label = ttk.Label(
                dashboard_frame,
                text=f"  Welcome to PhotoTwin - {VERSION}",
                style="Title.TLabel",
                image=self.icon,
                compound="top"
            )
        except tk.TclError:
            # Fallback if image not found
            title_label = ttk.Label(
                dashboard_frame,
                text=f"📷 Welcome to PhotoTwin - {VERSION}",
                style="Title.TLabel"
            )
        title_label.grid(row=1, column=1, columnspan=3, pady=(0, 15))

        # Stats cards (placeholders for future implementation)
        self._create_stat_card(
            dashboard_frame,
            row=2, column=1,
            title="Images Analyzed",
            value="0",
            icon="📷"
        )

        self._create_stat_card(
            dashboard_frame,
            row=2, column=2,
            title="Duplicates Found",
            value="0",
            icon="🔍"
        )

        self._create_stat_card(
            dashboard_frame,
            row=2, column=3,
            title="Images Renamed",
            value="0",
            icon="✏️"
        )

    def _create_stat_card(self, parent, row, column, title, value, icon):
        """
        Creates a statistics card.

        Args:
            parent: Parent widget
            row: Grid row
            column: Grid column
            title: Card title
            value: Statistical value
            icon: Icon/emoji
        """
        card = ttk.Frame(parent, relief="raised", borderwidth=1)
        card.grid(row=row, column=column, padx=10, pady=5, sticky='nsew')

        # Icon
        icon_label = ttk.Label(
            card,
            text=icon,
            style="Title.TLabel"
        )
        icon_label.pack(pady=(10, 5))

        # Value
        value_label = ttk.Label(
            card,
            text=value,
            style="Subtitle.TLabel"
        )
        value_label.pack()

        # Title
        title_label = ttk.Label(
            card,
            text=title
        )
        title_label.pack(pady=(5, 10))

    def _setup_help_section(self, parent):
        """
        Creates the help/documentation section with Quick Features Guide.

        Args:
            parent: Parent widget
        """
        help_frame = ttk.Labelframe(
            parent,
            text=" 📖 Quick Features Guide ",
            padding=15
        )
        help_frame.grid(row=2, column=1, sticky='nsew')
        help_frame.rowconfigure(1, weight=1)
        help_frame.columnconfigure(1, weight=1)

        # HtmlFrame for rendering Markdown as HTML
        self.html_frame = HtmlFrame(
            help_frame,
            messages_enabled=False
        )
        self.html_frame.grid(row=1, column=1, sticky='nsew')

        # Track current view for refresh
        self._current_view = 'quick'  # 'quick' or 'full'

        # Show quick help by default
        self._show_quick_help()

    def _show_quick_help(self):
        """Display quick features overview."""
        self._current_view = 'quick'  # Track current view

        features_text = """
# PhotoTwin - Quick Features Guide

PhotoTwin is a powerful image management tool with the following features:

## 🔍 ✎ Similarity Detection

- Find duplicate or similar images in your photo collection
- Advanced perceptual hashing algorithm for accurate detection
- Adjustable similarity threshold and hash resolution
- K-d Tree optimization for large datasets (>100 images)
- Interactive review interface to compare and archive duplicates

## ✏️ Batch Rename

- Automatically rename images using EXIF date/time metadata
- Format: YYYY-MM-DD_HH-MM[_suffix].extension
- Fallback to file modification date if EXIF data is unavailable
- Preview changes before applying
- Handle duplicate timestamps intelligently

## ⚙️ Settings

- Customize application theme (light/dark modes)
- Set default folder paths
- Adjust UI preferences
- All settings are automatically saved

## 💡 Getting Started

1. Select a folder containing images using the "Select Folder" button
2. Choose a feature from the top navigation bar:
   - **Similarity**: Find and manage duplicate images
   - **Rename**: Batch rename images by date
   - **Settings**: Customize your experience
3. Follow the on-screen instructions for each feature

---

**Tip**: Click the "📖 Help" button (top right) to view the complete documentation with architecture diagrams.
        """
        html_content = self._convert_markdown_to_html(features_text)
        self.html_frame.load_html(html_content)

    def _show_full_readme(self):
        """Display the full README.md documentation."""
        self._current_view = 'full'  # Track current view

        try:
            readme_path = self._get_readme_path()
            with open(readme_path, 'r', encoding='utf-8') as f:
                md_content = f.read()

            # Add note about Mermaid diagrams
            note = """
<div style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 10px; margin: 10px 0;">
<strong>📌 Note:</strong> Mermaid diagrams are not rendered in this view.
Click "Open in Browser" to view them with proper rendering.
</div>

"""
            html_content = note + self._convert_markdown_to_html(md_content)
            self.html_frame.load_html(html_content)
        except FileNotFoundError:
            error_html = """
<div style="background-color: #f8d7da; border-left: 4px solid #dc3545; padding: 10px; margin: 10px;">
<h3>❌ Error</h3>
<p>README.md file not found. Please ensure the file exists at the project root.</p>
</div>
            """
            self.html_frame.load_html(error_html)

    def _open_readme_in_browser(self):
        """
        Convert README.md to HTML and open in default browser.
        This ensures proper Markdown rendering with Mermaid diagrams support.
        """
        try:
            readme_path = self._get_readme_path()

            # Read the markdown content
            with open(readme_path, 'r', encoding='utf-8') as f:
                markdown_content = f.read()

            # Convert markdown to HTML with enhanced styling
            html_body = markdown.markdown(
                markdown_content,
                extensions=[
                    'markdown.extensions.tables',
                    'markdown.extensions.fenced_code',
                    'markdown.extensions.codehilite',
                    'markdown.extensions.toc',
                    'markdown.extensions.nl2br'
                ]
            )

            # Create full HTML document with CSS and Mermaid support
            html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>PhotoTwin Documentation</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script>mermaid.initialize({{startOnLoad:true}});</script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            line-height: 1.6;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
            color: #333;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 2px solid #0366d6;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #0366d6;
            border-bottom: 1px solid #e1e4e8;
            padding-bottom: 5px;
            margin-top: 30px;
        }}
        h3 {{
            color: #24292e;
            margin-top: 20px;
        }}
        code {{
            background-color: #f6f8fa;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', Consolas, monospace;
            font-size: 0.9em;
        }}
        pre {{
            background-color: #f6f8fa;
            padding: 16px;
            border-radius: 6px;
            overflow-x: auto;
            line-height: 1.45;
        }}
        pre code {{
            background-color: transparent;
            padding: 0;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
        }}
        th, td {{
            border: 1px solid #dfe2e5;
            padding: 8px 13px;
            text-align: left;
        }}
        th {{
            background-color: #f6f8fa;
            font-weight: 600;
        }}
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        ul, ol {{
            padding-left: 25px;
            margin: 10px 0;
        }}
        li {{
            margin: 5px 0;
        }}
        a {{
            color: #0366d6;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        blockquote {{
            border-left: 4px solid #dfe2e5;
            padding-left: 16px;
            margin-left: 0;
            color: #6a737d;
        }}
        hr {{
            border: 0;
            border-top: 1px solid #e1e4e8;
            margin: 24px 0;
        }}
        img {{
            max-width: 100%;
            height: auto;
        }}
        /* Mermaid diagram styling */
        .mermaid {{
            text-align: center;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    {html_body}
</body>
</html>"""

            # Create temp directory in user folder
            temp_dir = os.path.join(
                os.path.expanduser('~'), '.phototwin', 'temp')
            os.makedirs(temp_dir, exist_ok=True)

            # Write HTML file
            temp_html_path = os.path.join(temp_dir, 'phototwin_help.html')
            with open(temp_html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)

            # Open HTML in default browser
            if platform.system() == 'Windows':
                os.startfile(temp_html_path)
            else:
                opener = "open" if platform.system() == "darwin" else "xdg-open"
                import subprocess
                subprocess.run([opener, temp_html_path])

        except FileNotFoundError:
            error_html = """
<div style="background-color: #f8d7da; border-left: 4px solid #dc3545; padding: 10px; margin: 10px;">
<h3>❌ Error</h3>
<p>README.md file not found.</p>
</div>
            """
            self.html_frame.load_html(error_html)
        except Exception as e:
            error_html = f"""
<div style="background-color: #f8d7da; border-left: 4px solid #dc3545; padding: 10px; margin: 10px;">
<h3>❌ Error</h3>
<p>Failed to open README in browser: {str(e)}</p>
</div>
            """
            self.html_frame.load_html(error_html)

    def _get_readme_path(self):
        """
        Get the absolute path to docs/README.md file.

        Returns:
            str: Absolute path to docs/README.md

        Raises:
            FileNotFoundError: If docs/README.md is not found
        """
        # Navigate from src/ui/frames/welcome_frame.py to project root/docs
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(
            os.path.join(current_dir, '..', '..', '..'))
        readme_path = os.path.join(project_root, 'docs', 'README.md')

        if not os.path.exists(readme_path):
            raise FileNotFoundError(f"README.md not found at {readme_path}")

        return readme_path

    def _convert_markdown_to_html(self, md_content):
        """
        Convert Markdown content to HTML with theme-aware styling.

        Args:
            md_content (str): Markdown content to convert

        Returns:
            str: HTML content with CSS styling adapted to current theme
        """
        # Convert markdown to HTML with extensions
        html_body = markdown.markdown(
            md_content,
            extensions=[
                'markdown.extensions.tables',
                'markdown.extensions.fenced_code',
                'markdown.extensions.codehilite',
                'markdown.extensions.toc',
                'markdown.extensions.nl2br'
            ]
        )

        # Get current font size from settings (dynamic)
        current_font_size = self.controller.settings.font_size

        # Detect if theme is dark
        is_dark_theme = self._is_dark_theme()

        # Theme-aware colors
        if is_dark_theme:
            colors = {
                'bg': '#1e1e1e',
                'text': '#d4d4d4',
                'heading': '#4fc3f7',
                'border': '#3e3e3e',
                'code_bg': '#2d2d2d',
                'table_header': '#2a2a2a',
                'table_row_alt': '#252525',
                'link': '#4fc3f7',
                'blockquote': '#888888'
            }
        else:
            colors = {
                'bg': '#ffffff',
                'text': '#333333',
                'heading': '#0366d6',
                'border': '#e1e4e8',
                'code_bg': '#f6f8fa',
                'table_header': '#f6f8fa',
                'table_row_alt': '#f6f8fa',
                'link': '#0366d6',
                'blockquote': '#6a737d'
            }

        # Build HTML with theme-aware CSS
        html_template = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            font-size: {current_font_size + 5}px;
            line-height: 1.6;
            color: {colors['text']};
            background-color: {colors['bg']};
            padding: 20px;
            max-width: 1000px;
            margin: 0 auto;
        }}
        h1 {{
            border-bottom: 2px solid {colors['heading']};
            padding-bottom: 10px;
            color: {colors['heading']};
        }}
        h2 {{
            border-bottom: 1px solid {colors['border']};
            padding-bottom: 5px;
            color: {colors['heading']};
            margin-top: 24px;
        }}
        h3 {{
            color: {colors['text']};
            margin-top: 20px;
        }}
        code {{
            background-color: {colors['code_bg']};
            color: {colors['text']};
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', Courier, monospace;
            font-size: {current_font_size - 1}px;
        }}
        pre {{
            background-color: {colors['code_bg']};
            color: {colors['text']};
            padding: 16px;
            border-radius: 6px;
            overflow-x: auto;
            line-height: 1.45;
        }}
        pre code {{
            background-color: transparent;
            padding: 0;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
        }}
        th, td {{
            border: 1px solid {colors['border']};
            padding: 8px 13px;
            text-align: left;
            color: {colors['text']};
        }}
        th {{
            background-color: {colors['table_header']};
            font-weight: 600;
        }}
        tr:nth-child(even) {{
            background-color: {colors['table_row_alt']};
        }}
        ul, ol {{
            padding-left: 25px;
        }}
        li {{
            margin: 5px 0;
        }}
        a {{
            color: {colors['link']};
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        blockquote {{
            border-left: 4px solid {colors['border']};
            padding-left: 16px;
            margin-left: 0;
            color: {colors['blockquote']};
        }}
        hr {{
            border: 0;
            border-top: 1px solid {colors['border']};
            margin: 24px 0;
        }}
    </style>
</head>
<body>
    {html_body}
</body>
</html>
        """
        return html_template

    def _is_dark_theme(self):
        """
        Determine if the current theme is dark.

        Returns:
            bool: True if dark theme, False otherwise
        """
        current_theme = self.controller.settings.theme.lower()
        dark_themes = [
            'darkly', 'cyborg', 'superhero', 'solar',
            'vapor', 'dark', 'black', 'slate'
        ]
        return any(dark in current_theme for dark in dark_themes)

    def on_show(self):
        """Called when the frame is displayed."""
        # Update dashboard stats if needed
        self.update_stats()

        # Refresh help display if font size has changed
        self._refresh_help_if_needed()

    def update_stats(self):
        """Updates dashboard statistics (placeholder for future implementation)."""
        # TODO: Implement statistics tracking
        pass

    def _refresh_help_if_needed(self):
        """
        Refresh help display if font size has changed since last render.
        This ensures the help content respects updated settings.
        """
        # Check if font size has changed
        current_font_size = self.controller.settings.font_size
        if hasattr(self, '_last_rendered_font_size'):
            if self._last_rendered_font_size != current_font_size:
                # Font size changed, refresh the current view
                self._refresh_current_help_view()

        # Store current font size for next check
        self._last_rendered_font_size = current_font_size

    def _refresh_current_help_view(self):
        """
        Re-render the currently displayed help content.
        Preserves the current view (quick help or full readme).
        """
        # Re-render based on current view
        if self._current_view == 'full':
            self._show_full_readme()
        else:
            self._show_quick_help()

    def refresh_theme(self):
        """
        Public method to refresh help display when theme changes.
        Can be called by the controller when user changes theme in settings.
        """
        self._refresh_current_help_view()
