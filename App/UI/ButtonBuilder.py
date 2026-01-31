

from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt, QSize


class ButtonBuilder:

    
    def __init__(self, text: str = None):
        self.component = QtWidgets.QPushButton(text)
    
    def set_name(self, name: str) -> 'ButtonBuilder':
        self.component.setObjectName(name)
        return self
    
    def set_text(self, text: str) -> 'ButtonBuilder':
        self.component.setText(text)
        return self
    
    def set_style(self, style: str) -> 'ButtonBuilder':
        self.component.setStyleSheet(style)
        return self
    
    def set_click_handler(self, handler) -> 'ButtonBuilder':
        self.component.clicked.connect(handler)
        return self
    
    def set_cursor(self, cursor) -> 'ButtonBuilder':
        self.component.setCursor(cursor)
        return self
    
    def set_icon(self, icon) -> 'ButtonBuilder':
        self.component.setIcon(icon)
        return self
    
    def set_icon_size(self, width: int, height: int = None) -> 'ButtonBuilder':
        if height is None:
            height = width
        self.component.setIconSize(QSize(width, height))
        return self
    
    def set_tooltip(self, tooltip: str) -> 'ButtonBuilder':
        self.component.setToolTip(tooltip)
        return self
    
    def set_checkable(self, checkable: bool = True) -> 'ButtonBuilder':
        self.component.setCheckable(checkable)
        return self
    
    def set_checked(self, checked: bool = True) -> 'ButtonBuilder':
        self.component.setChecked(checked)
        return self
    
    def set_enabled(self, enabled: bool = True) -> 'ButtonBuilder':
        self.component.setEnabled(enabled)
        return self
    
    def set_fixed_size(self, width: int, height: int) -> 'ButtonBuilder':
        self.component.setFixedSize(width, height)
        return self
    
    def set_fixed_height(self, height: int) -> 'ButtonBuilder':
        self.component.setFixedHeight(height)
        return self
    
    def set_fixed_width(self, width: int) -> 'ButtonBuilder':
        self.component.setFixedWidth(width)
        return self
    
    def set_focus_policy(self, policy) -> 'ButtonBuilder':
        self.component.setFocusPolicy(policy)
        return self
    
    def build(self) -> QtWidgets.QPushButton:
        return self.component


def create_toolbar_button(text: str, style: str, callback=None, 
                          tooltip: str = None) -> QtWidgets.QPushButton:

    builder = ButtonBuilder(text) \
        .set_style(style) \
        .set_cursor(Qt.PointingHandCursor)
    
    if callback:
        builder.set_click_handler(callback)
    
    if tooltip:
        builder.set_tooltip(tooltip)
    
    return builder.build()
