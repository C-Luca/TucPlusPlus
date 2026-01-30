from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QPlainTextEdit,
    QPushButton,
    QToolButton,
    QButtonGroup,
)


class OutputPanel(QWidget):
    """Bottom Output panel with Build vs Program output and basic controls."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self._build_full_text = ""
        self._build_filter = "all"  # all|errors|warnings

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Controls row
        controls = QWidget(self)
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(8, 6, 8, 6)
        controls_layout.setSpacing(8)

        self.btn_clear = QPushButton("Clear")
        self.btn_copy = QPushButton("Copy")

        self.btn_wrap = QToolButton()
        self.btn_wrap.setText("Wrap")
        self.btn_wrap.setCheckable(True)
        self.btn_wrap.setChecked(False)

        self.filter_group = QButtonGroup(self)
        self.filter_group.setExclusive(True)
        self.btn_filter_all = QToolButton()
        self.btn_filter_all.setText("All")
        self.btn_filter_all.setCheckable(True)
        self.btn_filter_all.setChecked(True)
        self.btn_filter_errors = QToolButton()
        self.btn_filter_errors.setText("Errors")
        self.btn_filter_errors.setCheckable(True)
        self.btn_filter_warnings = QToolButton()
        self.btn_filter_warnings.setText("Warnings")
        self.btn_filter_warnings.setCheckable(True)
        for b in (self.btn_filter_all, self.btn_filter_errors, self.btn_filter_warnings):
            self.filter_group.addButton(b)

        controls_layout.addWidget(self.btn_clear)
        controls_layout.addWidget(self.btn_copy)
        controls_layout.addSpacing(8)
        controls_layout.addWidget(self.btn_wrap)
        controls_layout.addStretch()
        controls_layout.addWidget(self.btn_filter_all)
        controls_layout.addWidget(self.btn_filter_errors)
        controls_layout.addWidget(self.btn_filter_warnings)

        # Tabs
        self.tabs = QTabWidget(self)
        self.tabs.setDocumentMode(True)

        self.build_output = QPlainTextEdit(self)
        self.build_output.setReadOnly(True)
        self.program_output = QPlainTextEdit(self)
        self.program_output.setReadOnly(True)

        self.tabs.addTab(self.build_output, "Build")
        self.tabs.addTab(self.program_output, "Program")

        root.addWidget(controls)
        root.addWidget(self.tabs)

        # Wiring
        self.btn_clear.clicked.connect(self.clear_current)
        self.btn_copy.clicked.connect(self.copy_current)
        self.btn_wrap.toggled.connect(self._apply_wrap)
        self.btn_filter_all.toggled.connect(lambda checked: checked and self.set_build_filter("all"))
        self.btn_filter_errors.toggled.connect(lambda checked: checked and self.set_build_filter("errors"))
        self.btn_filter_warnings.toggled.connect(lambda checked: checked and self.set_build_filter("warnings"))
        self.tabs.currentChanged.connect(lambda _: self._apply_wrap(self.btn_wrap.isChecked()))

        self._apply_wrap(self.btn_wrap.isChecked())

    def set_active_tab(self, name: str):
        name = (name or "").lower()
        if name.startswith("b"):
            self.tabs.setCurrentIndex(0)
        elif name.startswith("p"):
            self.tabs.setCurrentIndex(1)

    def clear_current(self):
        if self.tabs.currentIndex() == 0:
            self.clear_build()
        else:
            self.clear_program()

    def copy_current(self):
        text = self.current_text_edit().toPlainText()
        cb = self.clipboard()
        if cb is not None:
            cb.setText(text)

    def clipboard(self):
        try:
            from PyQt5.QtWidgets import QApplication

            return QApplication.clipboard()
        except Exception:
            return None

    def current_text_edit(self) -> QPlainTextEdit:
        return self.build_output if self.tabs.currentIndex() == 0 else self.program_output

    def _apply_wrap(self, enabled: bool):
        mode = QPlainTextEdit.WidgetWidth if enabled else QPlainTextEdit.NoWrap
        try:
            self.build_output.setLineWrapMode(mode)
            self.program_output.setLineWrapMode(mode)
        except Exception:
            pass

    # Build output API (filtered)
    def set_build_filter(self, mode: str):
        self._build_filter = mode
        self._render_build_filtered()

    def clear_build(self):
        self._build_full_text = ""
        self.build_output.clear()

    def append_build(self, text: str):
        if not text:
            return
        self._build_full_text += text
        self._render_build_filtered()

    def set_build(self, text: str):
        self._build_full_text = text or ""
        self._render_build_filtered()

    def _render_build_filtered(self):
        lines = self._build_full_text.splitlines(True)
        mode = self._build_filter
        if mode == "errors":
            filtered = [ln for ln in lines if "error" in ln.lower()]
        elif mode == "warnings":
            filtered = [ln for ln in lines if "warning" in ln.lower()]
        else:
            filtered = lines
        self.build_output.setPlainText("".join(filtered))
        # keep cursor at end
        self.build_output.moveCursor(self.build_output.textCursor().End)

    # Program output API
    def clear_program(self):
        self.program_output.clear()

    def append_program(self, text: str):
        if not text:
            return
        self.program_output.moveCursor(self.program_output.textCursor().End)
        self.program_output.insertPlainText(text)
        self.program_output.moveCursor(self.program_output.textCursor().End)

