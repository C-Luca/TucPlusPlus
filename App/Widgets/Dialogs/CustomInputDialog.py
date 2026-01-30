"""
Custom input dialog for the IDE.

This module provides a styled input dialog that matches the IDE's theme.
"""

from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QSizePolicy
)
from App.Styles.window_styles import DIALOG_STYLE


class CustomInputDialog(QDialog):
    """
    A styled input dialog for the IDE.
    
    Usage:
        dlg = CustomInputDialog("New File", "Enter file name:", parent)
        if dlg.exec_() == QDialog.Accepted:
            name = dlg.getText()
    """
    
    def __init__(self, title: str, label_text: str, parent=None):
        """
        Initialize the dialog.
        
        Args:
            title: Dialog title
            label_text: Label text above the input field
            parent: Parent widget
        """
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(520, 270)
        self.setStyleSheet(DIALOG_STYLE)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(32, 18, 32, 18)
        
        # Title label
        title_label = QLabel(title)
        title_label.setObjectName("DialogTitle")
        layout.addWidget(title_label)
        
        # Description label
        label = QLabel(label_text)
        layout.addWidget(label)
        
        # Input container
        input_container = QtWidgets.QWidget()
        input_container.setFixedWidth(480)
        input_hbox = QHBoxLayout(input_container)
        input_hbox.setContentsMargins(0, 16, 0, 16)
        input_hbox.setSpacing(0)
        
        self.input = QLineEdit()
        self.input.setObjectName("DialogInput")
        self.input.setPlaceholderText("Type name here...")
        self.input.setFixedHeight(75)
        self.input.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.input.setFixedWidth(460)
        input_hbox.addWidget(self.input, 1)
        layout.addWidget(input_container)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)
        
        self.ok_btn = QPushButton("OK")
        self.cancel_btn = QPushButton("Cancel")
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.ok_btn)
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # Connect buttons
        self.ok_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
        
        # Allow Enter to submit
        self.input.returnPressed.connect(self.accept)
    
    def getText(self) -> str:
        """Return the text entered in the input field."""
        return self.input.text()
    
    def setText(self, text: str):
        """Set the initial text in the input field."""
        self.input.setText(text)
        self.input.selectAll()


def get_input(parent, title: str, label: str, default: str = "") -> tuple:
    """
    Show an input dialog and return the result.
    
    Args:
        parent: Parent widget
        title: Dialog title
        label: Label text
        default: Default input value
        
    Returns:
        Tuple of (text, ok) where ok is True if accepted
    """
    dlg = CustomInputDialog(title, label, parent)
    if default:
        dlg.setText(default)
    
    if dlg.exec_() == QDialog.Accepted:
        return dlg.getText(), True
    return "", False
