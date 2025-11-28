from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QFrame
from PyQt5.QtCore import Qt, pyqtSlot
from PyQt5.QtGui import QFont
import os

# Alignment flag - use 0x0084 for AlignCenter (AlignHCenter | AlignVCenter)
ALIGN_CENTER = 0x0084


class StatusBar(QWidget):
    """
    A status bar widget that displays:
    - Cursor position (line, column)
    - File encoding
    - Language mode
    - File status (saved/unsaved)
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StatusBar")
        self.setFixedHeight(28)
        
        self.setup_ui()
        self.apply_style()
        
    def setup_ui(self):
        """Setup the status bar layout and widgets."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.setSpacing(0)
        
        # Left side - File info
        self.file_status_label = QLabel("Ready")
        self.file_status_label.setObjectName("file_status")
        layout.addWidget(self.file_status_label)
        
        # Add stretch to push right items to the right
        layout.addStretch()
        
        # Right side items with separators
        
        # Selection info (characters selected) - moved before cursor position
        self.selection_label = QLabel("")
        self.selection_label.setObjectName("selection_info")
        self.selection_label.setMinimumWidth(80)
        self.selection_label.setAlignment(Qt.AlignmentFlag(ALIGN_CENTER))
        layout.addWidget(self.selection_label)
        
        layout.addWidget(self._create_separator())
        
        # Cursor position - moved after selection info
        self.cursor_label = QLabel("Ln 1, Col 1")
        self.cursor_label.setObjectName("cursor_position")
        self.cursor_label.setMinimumWidth(100)
        self.cursor_label.setAlignment(Qt.AlignmentFlag(ALIGN_CENTER))
        layout.addWidget(self.cursor_label)
        
        layout.addWidget(self._create_separator())
        
        # Encoding
        self.encoding_label = QLabel("UTF-8")
        self.encoding_label.setObjectName("encoding")
        self.encoding_label.setMinimumWidth(60)
        self.encoding_label.setAlignment(Qt.AlignmentFlag(ALIGN_CENTER))
        layout.addWidget(self.encoding_label)
        
        layout.addWidget(self._create_separator())
        
        # Language mode
        self.language_label = QLabel("C++")
        self.language_label.setObjectName("language_mode")
        self.language_label.setMinimumWidth(80)
        self.language_label.setAlignment(Qt.AlignmentFlag(ALIGN_CENTER))
        layout.addWidget(self.language_label)
        
    def _create_separator(self):
        """Create a vertical separator line."""
        separator = QFrame()
        separator.setFrameShape(QFrame.VLine)
        separator.setFrameShadow(QFrame.Plain)
        separator.setStyleSheet("color: #3d4450;")
        separator.setFixedWidth(1)
        return separator
        
    def apply_style(self):
        """Apply styling to the status bar."""
        self.setStyleSheet("""
            QWidget#StatusBar {
                background-color: #232830;
                border-top: 1px solid #1a1d23;
            }
            QLabel {
                color: #9ca3af;
                font-size: 12px;
                font-family: 'Segoe UI', 'Roboto', sans-serif;
                padding: 0 8px;
            }
            QLabel:hover {
                color: #e5e7eb;
            }
            QLabel#file_status {
                color: #78A083;
                font-weight: 500;
            }
            QLabel#cursor_position {
                color: #e5e7eb;
            }
        """)
        
    @pyqtSlot(int, int)
    def update_cursor_position(self, line, column):
        """Update the cursor position display."""
        self.cursor_label.setText(f"Ln {line}, Col {column}")
        
    @pyqtSlot(int)
    def update_selection_info(self, char_count):
        """Update the selection character count."""
        if char_count > 0:
            self.selection_label.setText(f"({char_count} selected)")
        else:
            self.selection_label.setText("")
            
    @pyqtSlot(str)
    def update_encoding(self, encoding):
        """Update the encoding display."""
        self.encoding_label.setText(encoding)
        
    @pyqtSlot(str)
    def update_language_mode(self, language):
        """Update the language mode display."""
        self.language_label.setText(language)
        
    @pyqtSlot(str)
    def update_file_status(self, status):
        """Update the file status message."""
        self.file_status_label.setText(status)
        
    def detect_language_from_file(self, file_path):
        """Detect and update language mode based on file extension."""
        if not file_path:
            self.update_language_mode("Plain Text")
            return
            
        ext = os.path.splitext(file_path)[1].lower()
        
        language_map = {
            '.cpp': 'C++',
            '.cc': 'C++',
            '.cxx': 'C++',
            '.c': 'C',
            '.h': 'C/C++ Header',
            '.hpp': 'C++ Header',
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.java': 'Java',
            '.cs': 'C#',
            '.html': 'HTML',
            '.css': 'CSS',
            '.json': 'JSON',
            '.xml': 'XML',
            '.md': 'Markdown',
            '.txt': 'Plain Text',
            '.rs': 'Rust',
            '.go': 'Go',
            '.rb': 'Ruby',
            '.php': 'PHP',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
        }
        
        language = language_map.get(ext, 'Plain Text')
        self.update_language_mode(language)
