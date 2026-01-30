import logging
import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QFrame, QFileDialog, QMessageBox,
                             QGridLayout, QSpacerItem, QSizePolicy, QScrollArea)
from PyQt5.QtGui import QFont, QPainter, QColor


HELLO_WORLD = """#include <iostream>
using namespace std;

int main() {
    cout << "Hello, world!" << endl;
    return 0;
}
"""

IO_TEMPLATE = """#include <iostream>
using namespace std;

int main(){
    int x;
    cin >> x;
    cout << x << endl;
}
"""

LOOPS_TEMPLATE = """#include <iostream>
using namespace std;

int main(){
    for(int i=0;i<5;i++) cout << i << ' ';
}
"""

ARRAYS_TEMPLATE = """#include <iostream>
using namespace std;

int main(){
    int arr[] = {1, 2, 3, 4, 5};
    int n = sizeof(arr) / sizeof(arr[0]);
    
    for(int i = 0; i < n; i++) {
        cout << arr[i] << " ";
    }
    return 0;
}
"""

FUNCTIONS_TEMPLATE = """#include <iostream>
using namespace std;

int add(int a, int b) {
    return a + b;
}

int main(){
    int result = add(5, 3);
    cout << "5 + 3 = " << result << endl;
    return 0;
}
"""

CLASSES_TEMPLATE = """#include <iostream>
#include <string>
using namespace std;

class Student {
public:
    string name;
    int age;
    
    Student(string n, int a) : name(n), age(a) {}
    
    void display() {
        cout << "Name: " << name << ", Age: " << age << endl;
    }
};

int main(){
    Student s("John", 20);
    s.display();
    return 0;
}
"""


class WelcomeWidget(QWidget):
    """Modern welcome screen with quick actions and templates."""
    
    # Style constants
    COLORS = {
        'bg': '#1e1e1e',
        'card_bg': '#23272b',
        'card_border': '#3d444d',
        'card_hover': '#2d323b',
        'accent': '#4a8f5d',
        'accent_green': '#4a8f5d',
        'accent_orange': '#f78166',
        'accent_purple': '#a371f7',
        'text_primary': '#e0e0e0',
        'text_secondary': '#a9b4c0',
        'text_muted': '#7a8694',
    }
    
    def __init__(self, ui, parent=None):
        super().__init__(parent)
        self.ui = ui
        self._bg_color = QColor(self.COLORS['bg'])
        self._setup_ui()
    
    def paintEvent(self, event):
        """Paint the background directly to ensure it's always visible."""
        painter = QPainter(self)
        painter.fillRect(self.rect(), self._bg_color)
        painter.end()
        super().paintEvent(event)
    
    def _setup_ui(self):
        """Set up the welcome screen UI."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Scroll area for small screens
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet(f"QScrollArea {{ background: {self.COLORS['bg']}; border: none; }}")
        
        # Scroll content widget
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        scroll_layout = QHBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(0)
        
        # Add left stretch for centering
        scroll_layout.addStretch(1)
        
        # Center container with responsive width
        center_widget = QWidget()
        center_widget.setStyleSheet("background: transparent;")
        center_widget.setMaximumWidth(900)
        # Removed fixed minimum width - now adapts to available space
        center_widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        center_layout = QVBoxLayout(center_widget)
        # Responsive margins - smaller on narrow screens
        center_layout.setContentsMargins(20, 40, 20, 40)
        center_layout.setSpacing(35)
        
        # Header section
        header = self._create_header()
        center_layout.addLayout(header)
        
        # Quick actions section
        actions_section = self._create_quick_actions()
        center_layout.addLayout(actions_section)
        
        # Templates section
        templates_section = self._create_templates_section()
        center_layout.addLayout(templates_section)
        
        # Add stretch to push content to top
        center_layout.addStretch()
        
        # Footer
        footer = self._create_footer()
        center_layout.addLayout(footer)
        
        scroll_layout.addWidget(center_widget)
        
        # Add right stretch for centering
        scroll_layout.addStretch(1)
        
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)
    
    def _create_header(self):
        """Create the header with logo and title."""
        layout = QVBoxLayout()
        layout.setSpacing(12)
        
        # Logo/Icon (using text emoji as placeholder)
        logo = QLabel("⚡")
        logo.setStyleSheet(f"""
            font-size: 48px;
            color: {self.COLORS['accent']};
        """)
        
        # Title
        title = QLabel("Welcome to TuC++")
        title.setStyleSheet(f"""
            color: {self.COLORS['text_primary']};
            font-size: 36px;
            font-weight: 700;
            letter-spacing: -0.5px;
        """)
        title.setWordWrap(True)
        
        # Subtitle
        subtitle = QLabel("A modern C++ IDE for learning and development")
        subtitle.setStyleSheet(f"""
            color: {self.COLORS['text_secondary']};
            font-size: 16px;
            font-weight: 400;
        """)
        subtitle.setWordWrap(True)
        
        layout.addWidget(logo)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        
        return layout
    
    def _create_quick_actions(self):
        """Create quick action buttons."""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Section title
        section_title = QLabel("Quick Start")
        section_title.setStyleSheet(f"""
            color: {self.COLORS['text_primary']};
            font-size: 16px;
            font-weight: 600;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        """)
        layout.addWidget(section_title)
        
        # Buttons in a responsive grid (wraps on narrow screens)
        buttons_layout = QGridLayout()
        buttons_layout.setSpacing(16)
        
        # New File button
        btn_new = self._create_action_button(
            "📄", "New File", "Create a new C++ file",
            self.COLORS['accent']
        )
        btn_new.clicked.connect(lambda: getattr(self.ui, "handle_new_file", lambda: None)())
        
        # Open Folder button
        btn_open = self._create_action_button(
            "📁", "Open Folder", "Open an existing project",
            self.COLORS['accent_orange']
        )
        btn_open.clicked.connect(lambda: getattr(self.ui, "handle_open_folder", lambda: None)())
        
        # Run Sample button
        btn_sample = self._create_action_button(
            "▶️", "Run Sample", "Try Hello World instantly",
            self.COLORS['accent_green']
        )
        btn_sample.clicked.connect(lambda: self._open_template(HELLO_WORLD, run_after=True))
        
        # Add to grid - will display in a row but can wrap
        buttons_layout.addWidget(btn_new, 0, 0)
        buttons_layout.addWidget(btn_open, 0, 1)
        buttons_layout.addWidget(btn_sample, 0, 2)
        
        # Set column stretch for responsive sizing
        buttons_layout.setColumnStretch(0, 1)
        buttons_layout.setColumnStretch(1, 1)
        buttons_layout.setColumnStretch(2, 1)
        
        layout.addLayout(buttons_layout)
        
        return layout
    
    def _create_action_button(self, icon, title, description, accent_color):
        """Create a styled action button with icon and description."""
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        # Responsive sizing - minimum size with ability to grow
        btn.setMinimumSize(180, 110)
        btn.setMaximumHeight(130)
        btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        # Create internal layout
        btn_layout = QVBoxLayout(btn)
        btn_layout.setContentsMargins(20, 18, 20, 18)
        btn_layout.setSpacing(10)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 32px; background: transparent;")
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {self.COLORS['text_primary']};
            font-size: 16px;
            font-weight: 600;
            background: transparent;
        """)
        
        # Description
        desc_label = QLabel(description)
        desc_label.setStyleSheet(f"""
            color: {self.COLORS['text_muted']};
            font-size: 13px;
            background: transparent;
        """)
        
        btn_layout.addWidget(icon_label)
        btn_layout.addWidget(title_label)
        btn_layout.addWidget(desc_label)
        btn_layout.addStretch()
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.COLORS['card_bg']};
                border: 1px solid {self.COLORS['card_border']};
                border-radius: 12px;
                text-align: left;
            }}
            QPushButton:hover {{
                background-color: {self.COLORS['card_hover']};
                border-color: {accent_color};
            }}
            QLabel {{
                background-color: transparent;
            }}
        """)
        
        return btn
    
    def _create_templates_section(self):
        """Create templates grid section."""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Section title
        section_title = QLabel("Templates")
        section_title.setStyleSheet(f"""
            color: {self.COLORS['text_primary']};
            font-size: 16px;
            font-weight: 600;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        """)
        layout.addWidget(section_title)
        
        # Templates grid - responsive 3 columns
        grid = QGridLayout()
        grid.setSpacing(12)
        
        templates = [
            ("Hello World", "Basic output example", HELLO_WORLD, "🌍"),
            ("Input/Output", "Read and write data", IO_TEMPLATE, "⌨️"),
            ("Loops", "For and while loops", LOOPS_TEMPLATE, "🔄"),
            ("Arrays", "Working with arrays", ARRAYS_TEMPLATE, "📊"),
            ("Functions", "Create reusable code", FUNCTIONS_TEMPLATE, "⚙️"),
            ("Classes", "Object-oriented basics", CLASSES_TEMPLATE, "🏗️"),
        ]
        
        for i, (name, desc, code, icon) in enumerate(templates):
            btn = self._create_template_button(icon, name, desc)
            btn.clicked.connect(lambda checked, c=code: self._open_template(c))
            grid.addWidget(btn, i // 3, i % 3)
        
        # Set column stretch for responsive sizing
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)
        
        layout.addLayout(grid)
        
        return layout
    
    def _create_template_button(self, icon, title, description):
        """Create a template button."""
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        # Responsive sizing - minimum size with ability to grow
        btn.setMinimumSize(200, 70)
        btn.setMaximumHeight(90)
        btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        btn_layout = QHBoxLayout(btn)
        btn_layout.setContentsMargins(18, 14, 18, 14)
        btn_layout.setSpacing(14)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 28px; background: transparent;")
        icon_label.setFixedWidth(36)
        
        # Text container
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {self.COLORS['text_primary']};
            font-size: 15px;
            font-weight: 600;
            background: transparent;
        """)
        
        desc_label = QLabel(description)
        desc_label.setStyleSheet(f"""
            color: {self.COLORS['text_muted']};
            font-size: 13px;
            background: transparent;
        """)
        
        text_layout.addWidget(title_label)
        text_layout.addWidget(desc_label)
        
        btn_layout.addWidget(icon_label)
        btn_layout.addLayout(text_layout)
        btn_layout.addStretch()
        
        # Arrow indicator
        arrow = QLabel("→")
        arrow.setStyleSheet(f"""
            color: {self.COLORS['text_muted']};
            font-size: 18px;
            background: transparent;
        """)
        btn_layout.addWidget(arrow)
        
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.COLORS['card_bg']};
                border: 1px solid {self.COLORS['card_border']};
                border-radius: 10px;
                text-align: left;
            }}
            QPushButton:hover {{
                background-color: {self.COLORS['card_hover']};
                border-color: {self.COLORS['accent']};
            }}
            QLabel {{
                background-color: transparent;
            }}
        """)
        
        return btn
    
    def _create_footer(self):
        """Create footer with tips or shortcuts."""
        layout = QVBoxLayout()
        
        tip = QLabel("💡 Tip: Press Ctrl+N to create a new file, Ctrl+O to open a folder")
        tip.setStyleSheet(f"""
            color: {self.COLORS['text_muted']};
            font-size: 13px;
        """)
        tip.setWordWrap(True)
        
        layout.addWidget(tip)
        
        return layout

    def _open_template(self, text: str, run_after: bool = False):
        try:
            # Create an actual file on disk:
            # - If a folder is open in Explorer, auto-create Template.cpp there (unique name).
            # - Otherwise, prompt the user for a save location.
            folder_path = ""
            try:
                if hasattr(self.ui, "file_model") and self.ui.file_model:
                    folder_path = self.ui.file_model.rootPath() or ""
            except Exception:
                folder_path = ""

            if folder_path and os.path.isdir(folder_path):
                base_name = "Template.cpp"
                candidate = os.path.join(folder_path, base_name)
                i = 1
                while os.path.exists(candidate):
                    candidate = os.path.join(folder_path, f"Template_{i}.cpp")
                    i += 1
                file_path = candidate
            else:
                default_dir = os.path.expanduser("~")
                file_path, _ = QFileDialog.getSaveFileName(
                    self,
                    "Create file from template",
                    os.path.join(default_dir, "Template.cpp"),
                    "C++ Files (*.cpp);;All Files (*)",
                )
                if not file_path:
                    return

            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(text)
            except Exception as e:
                QMessageBox.warning(self, "Template", f"Failed to create file:\n{e}")
                return

            # Open the file in the IDE (creates tab + sets editor context correctly).
            if hasattr(self.ui, "handle_open_file_path"):
                self.ui.handle_open_file_path(file_path)

            if run_after and hasattr(self.ui, "code_runner"):
                self.ui.code_runner.run_code()
        except Exception as e:
            logging.exception("WelcomeWidget._open_template error: %s", e)
