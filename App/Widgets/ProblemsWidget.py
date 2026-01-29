import logging
from dataclasses import dataclass
from typing import List, Optional

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem, QStackedWidget


@dataclass
class Problem:
    file_path: str
    line: int
    column: int
    severity: str  # "error" | "warning"
    message: str
    source: str = "build"  # "build" | "lsp"


class ProblemsWidget(QWidget):
    """Problems list with click-to-jump."""

    def __init__(self, ui=None, parent=None):
        super().__init__(parent)
        self.ui = ui
        self._problems: List[Problem] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget(self)

        self.empty_label = QLabel("Run to see errors and warnings.")
        self.empty_label.setWordWrap(True)
        self.empty_label.setStyleSheet("color: #a9b4c0; padding: 12px;")

        self.tree = QTreeWidget(self)
        self.tree.setColumnCount(2)
        self.tree.setHeaderLabels(["Problem", "Location"])
        self.tree.setHeaderHidden(False)
        self.tree.setRootIsDecorated(False)
        self.tree.setUniformRowHeights(True)
        self.tree.setStyleSheet("""
            QTreeWidget { background: #23272b; color: #e0e0e0; border: none; }
            QHeaderView::section { background: #23272b; color: #a9b4c0; border: none; padding: 6px; }
            QTreeWidget::item:selected { background: #2d323b; }
        """)

        self.stack.addWidget(self.empty_label)
        self.stack.addWidget(self.tree)
        layout.addWidget(self.stack)

        # Only use itemActivated to avoid double-trigger (Enter triggers both itemActivated and itemClicked)
        self.tree.itemActivated.connect(self._on_item_activated)

        self._set_empty(True)

    def _set_empty(self, empty: bool):
        self.stack.setCurrentIndex(0 if empty else 1)

    def set_problems(self, problems: List[Problem]):
        self._problems = problems or []
        self.tree.clear()

        if not self._problems:
            self._set_empty(True)
            return

        self._set_empty(False)
        for p in self._problems:
            loc = f"{p.file_path}:{p.line}:{p.column}"
            item = QTreeWidgetItem([p.message, loc])
            item.setData(0, Qt.UserRole, p)
            if p.severity == "error":
                item.setText(0, "Error: " + p.message)
            elif p.severity == "warning":
                item.setText(0, "Warning: " + p.message)
            self.tree.addTopLevelItem(item)

        self.tree.resizeColumnToContents(1)
        self.tree.setCurrentItem(self.tree.topLevelItem(0))

    def select_first_error(self):
        if self.tree.topLevelItemCount() == 0:
            return
        # Prefer first error
        for i in range(self.tree.topLevelItemCount()):
            it = self.tree.topLevelItem(i)
            p = it.data(0, Qt.UserRole)
            if getattr(p, "severity", "") == "error":
                self.tree.setCurrentItem(it)
                return
        self.tree.setCurrentItem(self.tree.topLevelItem(0))

    def _on_item_activated(self, item, *_args):
        p: Optional[Problem] = item.data(0, Qt.UserRole)
        if not p or not self.ui:
            return

        def jump():
            try:
                # Ensure file is opened in the main UI.
                if hasattr(self.ui, "handle_open_file_path") and p.file_path:
                    self.ui.handle_open_file_path(p.file_path)
                if hasattr(self.ui, "plainTextEdit") and self.ui.plainTextEdit and self.ui.plainTextEdit.text_edit:
                    self.ui.plainTextEdit.text_edit.move_cursor_to(max(1, p.line), max(1, p.column))
            except Exception as e:
                logging.exception("ProblemsWidget.jump() failed for file '%s': %s", getattr(p, 'file_path', 'unknown'), e)

        QTimer.singleShot(0, jump)

