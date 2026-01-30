"""
Button building utilities for the IDE.

This module provides the ButtonBuilder class for creating styled buttons
using the builder pattern.
"""

from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt, QSize


class ButtonBuilder:
    """
    Builder class for creating styled QPushButtons.
    
    Usage:
        button = ButtonBuilder("Click Me") \\
            .set_name("myButton") \\
            .set_style(my_style) \\
            .set_cursor(Qt.PointingHandCursor) \\
            .set_click_handler(my_callback) \\
            .build()
    """
    
    def __init__(self, text: str = None):
        """
        Initialize the ButtonBuilder.
        
        Args:
            text: Initial button text (optional)
        """
        self.component = QtWidgets.QPushButton(text)
    
    def set_name(self, name: str) -> 'ButtonBuilder':
        """Set the object name for the button."""
        self.component.setObjectName(name)
        return self
    
    def set_text(self, text: str) -> 'ButtonBuilder':
        """Set the button text."""
        self.component.setText(text)
        return self
    
    def set_style(self, style: str) -> 'ButtonBuilder':
        """Set the button stylesheet."""
        self.component.setStyleSheet(style)
        return self
    
    def set_click_handler(self, handler) -> 'ButtonBuilder':
        """Connect a click handler to the button."""
        self.component.clicked.connect(handler)
        return self
    
    def set_cursor(self, cursor) -> 'ButtonBuilder':
        """Set the cursor for the button."""
        self.component.setCursor(cursor)
        return self
    
    def set_icon(self, icon) -> 'ButtonBuilder':
        """Set the button icon."""
        self.component.setIcon(icon)
        return self
    
    def set_icon_size(self, width: int, height: int = None) -> 'ButtonBuilder':
        """Set the icon size for the button."""
        if height is None:
            height = width
        self.component.setIconSize(QSize(width, height))
        return self
    
    def set_tooltip(self, tooltip: str) -> 'ButtonBuilder':
        """Set the button tooltip."""
        self.component.setToolTip(tooltip)
        return self
    
    def set_checkable(self, checkable: bool = True) -> 'ButtonBuilder':
        """Make the button checkable."""
        self.component.setCheckable(checkable)
        return self
    
    def set_checked(self, checked: bool = True) -> 'ButtonBuilder':
        """Set the button checked state."""
        self.component.setChecked(checked)
        return self
    
    def set_enabled(self, enabled: bool = True) -> 'ButtonBuilder':
        """Set whether the button is enabled."""
        self.component.setEnabled(enabled)
        return self
    
    def set_fixed_size(self, width: int, height: int) -> 'ButtonBuilder':
        """Set a fixed size for the button."""
        self.component.setFixedSize(width, height)
        return self
    
    def set_fixed_height(self, height: int) -> 'ButtonBuilder':
        """Set a fixed height for the button."""
        self.component.setFixedHeight(height)
        return self
    
    def set_fixed_width(self, width: int) -> 'ButtonBuilder':
        """Set a fixed width for the button."""
        self.component.setFixedWidth(width)
        return self
    
    def set_focus_policy(self, policy) -> 'ButtonBuilder':
        """Set the focus policy for the button."""
        self.component.setFocusPolicy(policy)
        return self
    
    def build(self) -> QtWidgets.QPushButton:
        """Return the built button."""
        return self.component


def create_toolbar_button(text: str, style: str, callback=None, 
                          tooltip: str = None) -> QtWidgets.QPushButton:
    """
    Create a styled toolbar button.
    
    Args:
        text: Button text
        style: QSS style string
        callback: Optional click handler
        tooltip: Optional tooltip text
    
    Returns:
        Configured QPushButton
    """
    builder = ButtonBuilder(text) \
        .set_style(style) \
        .set_cursor(Qt.PointingHandCursor)
    
    if callback:
        builder.set_click_handler(callback)
    
    if tooltip:
        builder.set_tooltip(tooltip)
    
    return builder.build()
