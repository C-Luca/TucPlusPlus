"""
Widget-specific styles for the IDE.

This module provides styles for various widgets that are used across
the application. These are migrated from Utils/Styles/Utils.py for
consolidation.
"""

from .colors import Colors
import os
from PyQt5.QtGui import QFontDatabase

# Calculăm calea absolută către fișierul de font
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_BASE_DIR = os.path.dirname(_CURRENT_DIR)  # Ieșim din Styles/ în App/
ROBOTO_MONO_PATH = os.path.join(_BASE_DIR, "Fonts", "RobotoMono-Regular.ttf")

def load_editor_font():
    """Înregistrează fontul și returnează numele familiei."""
    font_id = QFontDatabase.addApplicationFont(ROBOTO_MONO_PATH)
    if font_id != -1:
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            return families[0]
        # Font registered but no families available
        print(f"Warning: Font loaded but no families found for: {ROBOTO_MONO_PATH}")
    else:
        print(f"Warning: Failed to load font from: {ROBOTO_MONO_PATH}")
    return "Monospace"  # Fallback dacă eșuează

#FONT_FAMILY = load_editor_font()
# Editor style
EDITOR_STYLE = f"""
QPlainTextEdit {{
    color: white;
    border: 1px solid #5c5f77;
    border-radius: 5px;
    padding: 5px;
}}
"""

# Editor font size (default)
EDITOR_FONT_SIZE = 20

# Completion popup style
COMPLETION_POPUP_STYLE = f"""
QListWidget {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.ACCENT};
    border-radius: 8px;
    padding: 4px;
    font-size: 14px;
}}
QListWidget::item {{
    padding: 6px 10px;
    border-radius: 4px;
}}
QListWidget::item:selected {{
    background-color: {Colors.ACCENT};
    color: {Colors.PRIMARY};
}}
QListWidget::item:hover {{
    background-color: {Colors.BACKGROUND_LIGHT};
}}
"""

# Terminal style
TERMINAL_STYLE = f"""
QPlainTextEdit {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.ACCENT};
    border: 1px solid {Colors.BORDER_MAIN};
    border-radius: 8px;
    padding: 8px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 14px;
}}
"""

# Standard button style  
STANDARD_BUTTON_STYLE = f"""
QPushButton {{
    color: #000;
    background-color: {Colors.PRIMARY};
    border: 1px solid #50727B;
    border-radius: 10px;
    padding: 5px 5px;
    font-family: 'Roboto Mono', 'Roboto', monospace;
    font-size: 22px;
    margin: 5px 5px;
}}
QPushButton:hover {{
    color: {Colors.PRIMARY};
    background-color: {Colors.ACCENT};
    border: 2px solid {Colors.PRIMARY};
}}
QPushButton:checked {{
    color: {Colors.PRIMARY};
    background-color: {Colors.ACCENT};
    border: 2px solid {Colors.PRIMARY};
}}
"""

# Settings dialog style
SETTINGS_STYLE = f"""
QDialog {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
}}
QLabel {{
    color: {Colors.TEXT_PRIMARY};
    font-size: 14px;
}}
QSpinBox, QComboBox {{
    background-color: {Colors.BACKGROUND_LIGHT};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.BORDER_MAIN};
    border-radius: 4px;
    padding: 4px 8px;
}}
QPushButton {{
    background-color: {Colors.PRIMARY};
    color: {Colors.ACCENT};
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
}}
QPushButton:hover {{
    background-color: {Colors.ACCENT};
    color: {Colors.PRIMARY};
}}
"""

# Font dropdown style
FONT_DROPDOWN_STYLE = f"""
QComboBox {{
    background-color: {Colors.BACKGROUND_LIGHT};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.BORDER_MAIN};
    border-radius: 4px;
    padding: 4px 8px;
    min-width: 150px;
}}
QComboBox::drop-down {{
    border: none;
}}
QComboBox QAbstractItemView {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    selection-background-color: {Colors.ACCENT};
    selection-color: {Colors.PRIMARY};
}}
"""

# File tab style
FILE_TAB_STYLE = f"""
QTabBar::tab {{
    background: {Colors.BACKGROUND_LIGHT};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.BORDER_MAIN};
    border-radius: 8px;
    padding: 8px 16px;
    margin: 2px;
}}
QTabBar::tab:selected {{
    background: {Colors.ACCENT};
    color: {Colors.PRIMARY};
}}
QTabBar::tab:hover {{
    background: {Colors.BACKGROUND_HOVER};
}}
"""

# Small menu button style
SMALL_MENU_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {Colors.PRIMARY};
    color: {Colors.ACCENT};
    border: 1px solid {Colors.ACCENT};
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 12px;
}}
QPushButton:hover {{
    background-color: {Colors.ACCENT};
    color: {Colors.PRIMARY};
}}
"""

# Info widget style
INFO_WIDGET_STYLE = f"""
QWidget {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
}}
QTreeWidget {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    border: none;
}}
QTreeWidget::item:selected {{
    background-color: {Colors.BACKGROUND_LIGHT};
}}
"""

# Main window style
MAIN_WINDOW_STYLE = f"""
QMainWindow {{
    background-color: {Colors.PRIMARY};
}}
"""

# Placeholder style (for tree views, labels)
PLACEHOLDER_STYLE = f"""
QLabel {{
    background-color: {Colors.PRIMARY};
    color: {Colors.ACCENT};
    font-family: 'Roboto Mono', 'Roboto', monospace;
    font-size: 14px;
    border: 1px solid #50727B;
}}
QTreeView {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    font-family: 'Roboto Mono', 'Roboto', monospace;
    font-size: 14px;
    border: 1px solid #50727B;
}}
"""

# Grid layout style
GRID_LAYOUT_STYLE = f"""
QWidget {{
    background-color: {Colors.PRIMARY};
    color: {Colors.TEXT_PRIMARY};
}}
"""
