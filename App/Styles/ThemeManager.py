

import logging
from PyQt5.QtCore import QObject, pyqtSignal, QSettings
from .colors import Colors


class ThemeManager(QObject):

    theme_changed = pyqtSignal(str)
    
    # Available UI themes
    THEMES = {
        'dark': {
            'name': 'Dark',
            'colors': {
                'background': Colors.BACKGROUND_MAIN,
                'background_dark': Colors.BACKGROUND_DARK,
                'background_light': Colors.BACKGROUND_LIGHT,
                'primary': Colors.PRIMARY,
                'accent': Colors.ACCENT,
                'text': Colors.TEXT_PRIMARY,
                'text_secondary': Colors.TEXT_SECONDARY,
                'border': Colors.BORDER_MAIN,
            }
        },
        'light': {
            'name': 'Light',
            'colors': {
                'background': '#ffffff',
                'background_dark': '#f0f0f0',
                'background_light': '#fafafa',
                'primary': '#e0e0e0',
                'accent': '#4a8f5d',
                'text': '#1a1a1a',
                'text_secondary': '#666666',
                'border': '#d0d0d0',
            }
        }
    }
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_theme = 'dark'
        self._load_settings()
    
    def _load_settings(self):
        try:
            settings = QSettings("Tuc", "CppIDE")
            loaded_theme = settings.value("ui_theme", "dark", type=str)
            
            # Validate the loaded theme against known themes
            if loaded_theme in self.THEMES:
                self._current_theme = loaded_theme
            else:
                # Invalid theme saved - reset to default and log warning
                logging.warning(
                    "Invalid saved theme '%s' not found in available themes %s; "
                    "resetting to default 'dark'",
                    loaded_theme, list(self.THEMES.keys())
                )
                self._current_theme = "dark"
                # Write corrected value back to QSettings
                settings.setValue("ui_theme", self._current_theme)
        except Exception as e:
            logging.debug("Could not load theme settings: %s", e)
            self._current_theme = "dark"
    
    def _save_settings(self):
        try:
            settings = QSettings("Tuc", "CppIDE")
            settings.setValue("ui_theme", self._current_theme)
        except Exception as e:
            logging.debug("Could not save theme settings: %s", e)
    
    @property
    def current_theme(self) -> str:
        return self._current_theme
    
    @property
    def current_colors(self) -> dict:
        return self.THEMES.get(self._current_theme, self.THEMES['dark'])['colors']
    
    def get_available_themes(self) -> list:
        return list(self.THEMES.keys())
    
    def set_theme(self, theme_name: str):

        if theme_name not in self.THEMES:
            logging.warning("Unknown theme: %s", theme_name)
            return
        
        if theme_name == self._current_theme:
            return
        
        self._current_theme = theme_name
        self._save_settings()
        self.theme_changed.emit(theme_name)
    
    def get_color(self, color_name: str) -> str:

        colors = self.current_colors
        return colors.get(color_name, Colors.TEXT_PRIMARY)


# Global theme manager instance
_theme_manager = None


def get_theme_manager() -> ThemeManager:

    global _theme_manager
    if _theme_manager is None:
        _theme_manager = ThemeManager()
    return _theme_manager


def apply_theme_to_widget(widget, theme_manager: ThemeManager = None):

    if theme_manager is None:
        theme_manager = get_theme_manager()
    
    colors = theme_manager.current_colors
    
    # Apply basic styling based on widget type
    try:
        from PyQt5.QtWidgets import QWidget
        if isinstance(widget, QWidget):
            bg = colors.get('background', Colors.BACKGROUND_MAIN)
            text = colors.get('text', Colors.TEXT_PRIMARY)
            widget.setStyleSheet(f"background-color: {bg}; color: {text};")
    except Exception as e:
        logging.debug("Could not apply theme to widget: %s", e)
