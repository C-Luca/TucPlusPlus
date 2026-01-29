import logging
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QMessageBox


class CommandPaletteDialog(QDialog):
    """Lightweight command palette (Ctrl+Shift+P)."""

    def __init__(self, parent=None, commands=None):
        super().__init__(parent)
        self.setWindowTitle("Command Palette")
        self.setWindowFlags(self.windowFlags() | Qt.Tool)
        self.setModal(True)
        self.resize(520, 360)

        self._commands = commands or []  # list of (label, callable)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.search = QLineEdit(self)
        self.search.setPlaceholderText("Type a command…")
        self.list = QListWidget(self)

        layout.addWidget(self.search)
        layout.addWidget(self.list)

        self.search.textChanged.connect(self._render)
        self.list.itemActivated.connect(self._run_item)

        self._render()

    def set_commands(self, commands):
        self._commands = commands or []
        self._render()

    def open_and_focus(self):
        self.search.setText("")
        self._render()
        self.show()
        self.raise_()
        self.activateWindow()
        self.search.setFocus()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close()
            return
        if e.key() == Qt.Key_Return or e.key() == Qt.Key_Enter:
            it = self.list.currentItem()
            if it is not None:
                self._run_item(it)
            return
        super().keyPressEvent(e)

    def _render(self):
        q = (self.search.text() or "").strip().lower()
        self.list.clear()
        for label, fn in self._commands:
            if q and q not in label.lower():
                continue
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, fn)
            self.list.addItem(item)
        if self.list.count() > 0:
            self.list.setCurrentRow(0)

    def _run_item(self, item):
        fn = item.data(Qt.UserRole)
        label = item.text() if item else "Unknown"
        self.close()
        try:
            fn()
        except Exception as e:
            logging.exception("Command '%s' failed: %s", label, e)
            try:
                QMessageBox.warning(
                    self.parent(),
                    "Command Failed",
                    f"The command '{label}' failed:\n{e}"
                )
            except Exception:
                pass

