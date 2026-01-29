import logging
import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QFileDialog, QMessageBox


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


class WelcomeWidget(QWidget):
    def __init__(self, ui, parent=None):
        super().__init__(parent)
        self.ui = ui

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        title = QLabel("Welcome to TuC++")
        title.setStyleSheet("color: #e0e0e0; font-size: 24px; font-weight: 700;")
        subtitle = QLabel("Start quickly with a folder or a template.")
        subtitle.setStyleSheet("color: #a9b4c0; font-size: 14px;")

        root.addWidget(title)
        root.addWidget(subtitle)

        row = QHBoxLayout()
        row.setSpacing(12)

        btn_new = QPushButton("New C++ file")
        btn_open = QPushButton("Open folder")
        btn_sample = QPushButton("Run sample (Hello World)")

        for b in (btn_new, btn_open, btn_sample):
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("""
                QPushButton {
                    background: #23272b;
                    color: #e0e0e0;
                    border: 1px solid #2d323b;
                    border-radius: 10px;
                    padding: 10px 12px;
                    font-size: 14px;
                }
                QPushButton:hover { background: #2d323b; }
            """)

        row.addWidget(btn_new)
        row.addWidget(btn_open)
        row.addWidget(btn_sample)
        row.addStretch()
        root.addLayout(row)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #1e222a;")
        root.addWidget(sep)

        templates_title = QLabel("Templates")
        templates_title.setStyleSheet("color: #e0e0e0; font-size: 16px; font-weight: 600;")
        root.addWidget(templates_title)

        btn_hw = QPushButton("Hello World")
        btn_io = QPushButton("Input / Output")
        btn_loops = QPushButton("Loops")
        for b in (btn_hw, btn_io, btn_loops):
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    background: #23272b;
                    color: #e0e0e0;
                    border: 1px solid #2d323b;
                    border-radius: 10px;
                    padding: 10px 12px;
                    font-size: 14px;
                }
                QPushButton:hover { background: #2d323b; }
            """)
            root.addWidget(b)

        root.addStretch()

        btn_new.clicked.connect(lambda: getattr(self.ui, "handle_new_file", lambda: None)())
        btn_open.clicked.connect(lambda: getattr(self.ui, "handle_open_folder", lambda: None)())
        btn_sample.clicked.connect(lambda: self._open_template(HELLO_WORLD, run_after=True))
        btn_hw.clicked.connect(lambda: self._open_template(HELLO_WORLD))
        btn_io.clicked.connect(lambda: self._open_template(IO_TEMPLATE))
        btn_loops.clicked.connect(lambda: self._open_template(LOOPS_TEMPLATE))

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

