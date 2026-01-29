"""
Main window styles for the IDE.

This module contains all QSS/stylesheet definitions for the main window components.
"""

from .colors import Colors


# Menu button style (pill-shaped section buttons)
MENU_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {Colors.PRIMARY};
    color: {Colors.ACCENT};
    border: 2px solid {Colors.ACCENT};
    border-radius: 15px;
    padding: 5px 5px;
    font-size: 22px;
    font-family: 'Roboto Mono', 'Roboto', monospace;
    min-width: 15px;
    min-height: 10px;
}}
QPushButton:hover, QPushButton:checked {{
    background-color: {Colors.ACCENT};
    color: {Colors.PRIMARY};
    border: 2px solid {Colors.PRIMARY};
}}
QPushButton::menu-indicator {{
    image: none;
    width: 0px;
    height: 0px;
}}
"""

# Section layout style - targets the container widget, not the layout itself
# (QSS only targets QWidget subclasses, not layouts)
SECTION_LAYOUT_STYLE = f"""
QWidget#section_layout_container {{
    background-color: {Colors.BACKGROUND_MAIN};
}}
"""

# Dropdown menu style
MENU_STYLE = f"""
QMenu {{
    background-color: {Colors.PRIMARY};
    border: 2px solid {Colors.ACCENT};
    border-radius: 10px;
    padding: 8px;
    min-width: 200px;
}}
QMenu::item {{
    background-color: transparent;
    color: {Colors.ACCENT};
    padding: 8px 24px;
    border-radius: 8px;
    min-width: 180px;
}}
QMenu::item:selected {{
    background-color: {Colors.ACCENT};
    color: {Colors.PRIMARY};
}}
"""

# Shortcut bar button style
NUMBER_BAR_BUTTON_STYLE = f"""
QPushButton#shortcutButton {{
    background-color: {Colors.PRIMARY} !important;
    color: {Colors.ACCENT};
    border: none;
    border-radius: 8px;
    padding: 6px 0px;
    font-size: 16px;
    min-width: 120px;
    min-height: 36px;
    margin: 2px 0px;
}}
QPushButton#shortcutButton:hover, QPushButton#shortcutButton:checked {{
    background-color: {Colors.ACCENT} !important;
    color: {Colors.PRIMARY};
}}
"""

# Standard toolbar button style
TOOLBAR_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    border: 1px solid {Colors.BORDER_MAIN};
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 14px;
    min-height: 34px;
}}
QPushButton:hover {{
    background-color: {Colors.BACKGROUND_LIGHT};
    border-color: {Colors.BORDER_LIGHT};
}}
QPushButton:pressed {{
    background-color: {Colors.BACKGROUND_DARKEST};
}}
QPushButton:disabled {{
    color: {Colors.TEXT_MUTED};
    border-color: #2a2f37;
    background-color: {Colors.BACKGROUND_MAIN};
}}
"""

# Primary (accent) toolbar button style
TOOLBAR_PRIMARY_BUTTON_STYLE = f"""
QPushButton {{
    background-color: {Colors.ACCENT};
    color: {Colors.BACKGROUND_DARKEST};
    border: 1px solid {Colors.ACCENT};
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 14px;
    font-weight: 600;
    min-height: 34px;
}}
QPushButton:hover {{
    background-color: {Colors.ACCENT_LIGHT};
    border-color: {Colors.ACCENT_LIGHT};
}}
QPushButton:pressed {{
    background-color: {Colors.ACCENT_DARK};
    border-color: {Colors.ACCENT_DARK};
}}
QPushButton:disabled {{
    color: {Colors.PRIMARY};
    background-color: {Colors.ACCENT_MUTED};
    border-color: {Colors.ACCENT_MUTED};
}}
"""

# Menu bar style
MENU_BAR_STYLE = f"""
QMenuBar {{
    background: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    padding: 0px 6px;
    border-bottom: 1px solid {Colors.BACKGROUND_DARK};
    font-size: 13px;
}}
QMenuBar::item {{
    background: transparent;
    padding: 5px 8px;
    margin: 0px 2px;
    border-radius: 6px;
}}
QMenuBar::item:selected {{
    background: {Colors.BACKGROUND_LIGHT};
}}
"""

# Tab widget style
TAB_WIDGET_STYLE = f"""
QTabWidget {{
    border: none;
    outline: none;
    background-color: {Colors.PRIMARY};
}}
QTabWidget::pane {{
    border: none;
    outline: none;
    background-color: {Colors.PRIMARY};
    margin: 0px;
    padding: 0px;
}}
QTabWidget::tab-bar {{
    border: none;
    outline: none;
    background-color: {Colors.PRIMARY};
}}
QTabBar {{
    border: none;
    outline: none;
    background-color: {Colors.PRIMARY};
}}
QTabBar::tab {{
    background-color: {Colors.PRIMARY};
    color: {Colors.ACCENT};
    border: none;
    outline: none;
    padding: 8px 16px;
    margin: 0px;
}}
QTabBar::tab:selected {{
    background-color: {Colors.ACCENT};
    color: {Colors.PRIMARY};
    border: none;
    outline: none;
}}
"""

# Tree view (file explorer) style
TREE_VIEW_STYLE = f"""
QTreeView {{
    background: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    border: 2px solid {Colors.BACKGROUND_DARK};
    font-size: 16px;
    padding: 8px 0 8px 10px;
    font-family: 'Roboto Mono', 'Roboto', monospace;
    border-radius: 8px;
}}
QTreeView::item:selected {{
    background: {Colors.BACKGROUND_LIGHT};
    color: {Colors.ACCENT_BRIGHT};
}}
QTreeView::item:hover {{
    background: {Colors.BACKGROUND_HOVER};
}}
"""

# Sidebar header style
SIDEBAR_HEADER_STYLE = f"""
QWidget {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {Colors.BACKGROUND_MAIN}, stop:1 #263445);
    border-bottom: 2px solid {Colors.BACKGROUND_DARK};
    padding-top: 8px;
    padding-bottom: 4px;
}}
"""

# Sidebar icon bar style
SIDEBAR_ICON_BAR_STYLE = f"""
QWidget {{
    background: {Colors.BACKGROUND_MAIN};
    border-bottom: 2px solid {Colors.BACKGROUND_DARK};
    padding: 6px 0 6px 0;
}}
QPushButton {{
    background: {Colors.BACKGROUND_MAIN};
    min-width: 38px;
    min-height: 38px;
    max-width: 38px;
    max-height: 38px;
    margin: 0 8px;
    border-radius: 8px;
    color: #b0b0b0;
    font-size: 20px;
}}
QPushButton:hover {{
    background: {Colors.ACCENT};
    color: {Colors.BACKGROUND_MAIN};
    border: 1.2px solid {Colors.ACCENT_BRIGHT};
}}
"""

# Explorer search box style
EXPLORER_SEARCH_STYLE = f"""
QLineEdit {{
    margin: 8px 12px 8px 12px;
    padding: 8px 10px;
    border-radius: 8px;
    border: 1px solid {Colors.BACKGROUND_DARK};
    background: {Colors.BACKGROUND_MAIN};
    color: {Colors.TEXT_PRIMARY};
    font-size: 14px;
}}
QLineEdit:focus {{
    border: 1px solid {Colors.BORDER_LIGHT};
}}
"""

# Dialog style
DIALOG_STYLE = f"""
QDialog {{
    background-color: {Colors.BACKGROUND_MAIN};
    border-radius: 16px;
    min-height: 220px;
}}
QLabel#DialogTitle {{
    color: {Colors.ACCENT};
    font-size: 22px;
    font-weight: bold;
    margin-bottom: 18px;
    qproperty-alignment: AlignCenter;
}}
QLabel {{
    color: {Colors.ACCENT};
    font-size: 18px;
    font-weight: bold;
    margin-bottom: 10px;
    background: transparent;
    border: none;
    border-radius: 12px;
}}
QLineEdit#DialogInput {{
    background: #181b1f;
    color: {Colors.TEXT_PRIMARY};
    border: 2px solid {Colors.ACCENT};
    border-radius: 12px;
    font-size: 20px;
    padding: 10px 18px;
    margin-bottom: 28px;
}}
QPushButton {{
    background-color: {Colors.PRIMARY};
    color: {Colors.ACCENT};
    border: none;
    border-radius: 10px;
    font-size: 20px;
    padding: 12px 36px;
    margin: 0 16px;
}}
QPushButton:hover {{
    background-color: {Colors.ACCENT};
    color: {Colors.PRIMARY};
}}
"""

# Move button style (explorer)
MOVE_BUTTON_STYLE = f"""
QPushButton {{
    background: {Colors.BACKGROUND_MAIN};
    border: 1.5px solid {Colors.ACCENT};
    color: {Colors.ACCENT};
    font-size: 22px;
    border-radius: 10px;
}}
QPushButton:hover {{
    background: {Colors.ACCENT};
    color: {Colors.BACKGROUND_MAIN};
    border: 1.5px solid {Colors.ACCENT_BRIGHT};
}}
"""

# Close button style (explorer)
CLOSE_BUTTON_STYLE = f"""
QPushButton {{
    background: {Colors.BACKGROUND_MAIN};
    border: 1.5px solid {Colors.ERROR};
    color: {Colors.ERROR};
    font-size: 22px;
    border-radius: 10px;
}}
QPushButton:hover {{
    background: {Colors.ERROR};
    color: {Colors.TEXT_BRIGHT};
    border: 1.5px solid {Colors.TEXT_BRIGHT};
}}
"""

# Status label style  
STATUS_LABEL_STYLE = f"color: {Colors.TEXT_SECONDARY}; padding-left: 4px; padding-right: 4px;"

# Root folder label style
ROOT_FOLDER_LABEL_STYLE = f"color: {Colors.ACCENT}; font-size: 26px; font-weight: bold; padding: 12px 0 12px 16px;"

# Explorer title label style
EXPLORER_TITLE_STYLE = f"""
QLabel {{
    color: {Colors.ACCENT_BRIGHT};
    font-size: 20px;
    font-weight: bold;
    letter-spacing: 1.5px;
    padding-top: 2px;
    padding-bottom: 2px;
}}
"""

# Sidebar container style
SIDEBAR_CONTAINER_STYLE = f"background: {Colors.BACKGROUND_MAIN}; border: 2px solid {Colors.BACKGROUND_DARK}; border-radius: 12px;"

# Splitter style - properly formatted with all properties inside selectors
SPLITTER_STYLE = f"""
QSplitter::handle {{
    background: transparent;
    border: none;
}}
QSplitter {{
    background: {Colors.PRIMARY};
}}
"""

# Central widget style
CENTRAL_WIDGET_STYLE = f"background-color: {Colors.PRIMARY};"
