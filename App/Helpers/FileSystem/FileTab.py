from PyQt5.QtWidgets import QTabBar, QPlainTextEdit, QMessageBox
from PyQt5.QtGui import QTextCursor
from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt, QProcess, QDir, QSysInfo, QEvent, pyqtSignal
import os
import uuid
from Utils.Styles.Utils import FILE_TAB_STYLE
from App.Widgets.editor import TextEditor
from App.Widgets.PdfViewer import PdfViewerWidget


class File_Tab_Bar(QTabBar):
    tabClicked = pyqtSignal(int)

    # Styles for selected vs unselected tabs
    TAB_STYLE_SELECTED = "background: #4a5568; border-radius: 16px; border: 3px solid #78A083;"
    TAB_STYLE_UNSELECTED = "background: #31395a; border-radius: 16px; border: 3px solid #5a6577;"
    LABEL_STYLE_SELECTED = "color: #ffffff; font-size: 22px; font-weight: 600; padding: 4px 0;"
    LABEL_STYLE_UNSELECTED = "color: #a0aec0; font-size: 22px; font-weight: 600; padding: 4px 0;"

    def __init__(self, parent=None, ui = None):
        super(File_Tab_Bar, self).__init__(parent)
        self.ui = ui
        self.setObjectName("file_tab_bar")
        self.setTabsClosable(False)  # Dezactivez butonul de close nativ
        self.setMovable(True)
        self.setFixedHeight(48)
        self.setStyleSheet(FILE_TAB_STYLE)
        self.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.setLayoutDirection(Qt.LeftToRight)

        self.default_file_name = "Untitled"
        self.tabCloseRequested.connect(self.close_tab)
        self.currentChanged.connect(self.tab_switch)
        self.tabMoved.connect(self.tab_moved)

        self.opened_files = []
        self.editors = {}
        self.tab_widgets = {}
        self.tab_labels = {}
        self.saved_content = {}
        self.tab_metadata = {}

        # In Beginner mode we start with the Welcome screen (no noisy Untitled tab).
        start_with_untitled = True
        try:
            # Prefer persisted setting; default is Beginner mode = True.
            from PyQt5.QtCore import QSettings
            settings = QSettings("Tuc", "CppIDE")
            is_beginner = settings.value("ui_beginner_mode", True, type=bool)
            if is_beginner:
                start_with_untitled = False
        except Exception:
            pass

        if start_with_untitled:
            self.add_new_tab(self.default_file_name, None)

    def reconnect_close_buttons(self):
        for i in range(self.count()):
            tab_widget = self.tabButton(i, QTabBar.LeftSide)
            if tab_widget:
                for j in range(tab_widget.layout().count()):
                    item = tab_widget.layout().itemAt(j)
                    widget = item.widget()
                    if isinstance(widget, QtWidgets.QPushButton):
                        try:
                            widget.clicked.disconnect()
                        except Exception:
                            pass
                        widget.clicked.connect(lambda _, idx=i: self.close_tab(idx))

    def update_tab_styles(self):
        """Update visual styling to indicate which tab is selected."""
        current = self.currentIndex()
        for i in range(self.count()):
            tab_widget = self.tabButton(i, QTabBar.LeftSide)
            if tab_widget:
                is_selected = (i == current)
                tab_widget.setStyleSheet(
                    self.TAB_STYLE_SELECTED if is_selected else self.TAB_STYLE_UNSELECTED
                )
                # Also update the label color
                if i in self.tab_labels:
                    try:
                        self.tab_labels[i].setStyleSheet(
                            self.LABEL_STYLE_SELECTED if is_selected else self.LABEL_STYLE_UNSELECTED
                        )
                    except RuntimeError:
                        pass

    def add_new_tab(self, name, file_path, saved=False, content=None, tab_type="text"):
        if tab_type == "pdf" and not file_path:
            QMessageBox.warning(self, "PDF Viewer", "Cannot open unnamed PDF file.")
            return
        index = self.count()
        # Custom tab widget
        tab_widget = QtWidgets.QWidget()
        tab_layout = QtWidgets.QHBoxLayout(tab_widget)
        tab_layout.setContentsMargins(16, 0, 16, 0)
        tab_layout.setSpacing(14)
        label = QtWidgets.QLabel(name)
        label.setStyleSheet(self.LABEL_STYLE_UNSELECTED)  # Will be updated by update_tab_styles()
        close_btn = QtWidgets.QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background: #263445;
                border: 2px solid #aee9d1;
                color: #aee9d1;
                font-size: 20px;
                border-radius: 16px;
                padding: 0;
            }
            QPushButton:hover {
                background: #e57373;
                color: #fff;
                border: 2px solid #fff;
            }
        """)
        close_btn.clicked.connect(lambda _, i=index: self.close_tab(i))
        tab_layout.addWidget(label)
        tab_layout.addWidget(close_btn)
        tab_layout.addStretch(0)
        tab_widget.setStyleSheet(self.TAB_STYLE_UNSELECTED)  # Will be updated by update_tab_styles()
        self.addTab("")
        self.setTabButton(index, QTabBar.LeftSide, tab_widget)
        self.opened_files.append(file_path)

        doc_widget = None
        if tab_type == "pdf":
            try:
                doc_widget = PdfViewerWidget(self.ui.document_stack)
                doc_widget.load_pdf(file_path)
            except ImportError as exc:
                QMessageBox.critical(self, "PDF Viewer", str(exc))
                self.removeTab(index)
                self.opened_files.pop()
                return
        else:
            doc_widget = TextEditor(tab_index=index)
            doc_widget.file_path = file_path
            doc_widget.tab_index = index
            if file_path:
                tab_key = file_path
            else:
                tab_key = f"{name}_{uuid.uuid4()}"
            doc_widget.tab_key = tab_key
            doc_widget.textChangedWithIndex.connect(self.mark_tab_unsaved)
            if content is not None:
                doc_widget.ignore_text_changed = True
                doc_widget.setPlainText(content)
                doc_widget.saved = True
                doc_widget.ignore_text_changed = False
            else:
                doc_widget.saved = saved
            self.saved_content[tab_key] = content if content is not None else ""
            if file_path and content is not None:
                self.mark_tab_saved(index)
            self.editors[index] = doc_widget

        self.tab_widgets[index] = doc_widget
        self.tab_metadata[index] = {"type": tab_type, "file_path": file_path}

        if tab_type == "pdf":
            self.ui.show_document_widget(doc_widget)
        else:
            self.ui.show_editor_host()
            self.ui.plainTextEdit.switch_text_edit(doc_widget)

        self.setCurrentIndex(index)
        self.tab_labels[index] = label
        self.update_tab_saved_indicator(index)
        self.reconnect_close_buttons()
        self.update_tab_styles()

    def update_tab_saved_indicator(self, index):
        if not hasattr(self, 'tab_labels') or index not in self.tab_labels:
            return
        try:
            label = self.tab_labels[index]
            if not label:
                return
            name = label.text().lstrip("• ")
            is_saved = True
            if index in self.editors:
                is_saved = self.editors[index].saved
            if not is_saved:
                if not name.startswith("• "):
                    label.setText("• " + name)
            else:
                label.setText(name)
        except RuntimeError:
            if index in self.tab_labels:
                del self.tab_labels[index]

    def mark_tab_unsaved(self, index):
        if index in self.editors:
            editor = self.editors[index]
            tab_key = editor.tab_key
            current_content = editor.toPlainText()
            if current_content != self.saved_content.get(tab_key, ""):
                editor.saved = False
            else:
                editor.saved = True
            self.update_tab_saved_indicator(index)

    def mark_tab_saved(self, index):
        if index in self.editors:
            editor = self.editors[index]
            tab_key = editor.tab_key
            self.saved_content[tab_key] = editor.toPlainText()
            editor.saved = True
            self.update_tab_saved_indicator(index)

    def close_tab(self, index):
        tab_type = self.tab_metadata.get(index, {}).get("type", "text")
        if index in self.editors:
            editor = self.editors[index]
            tab_key = editor.tab_key
            if tab_key in self.saved_content:
                del self.saved_content[tab_key]
            del self.editors[index]
        if index in self.tab_widgets:
            widget = self.tab_widgets[index]
            if tab_type == "pdf":
                self.ui.remove_document_widget(widget)
            del self.tab_widgets[index]
        if index in self.tab_metadata:
            del self.tab_metadata[index]
        if index in self.tab_labels:
            del self.tab_labels[index]
        if index < len(self.opened_files):
            del self.opened_files[index]
        self.removeTab(index)
        # Reindex auxiliary mappings (editors, tab_labels, opened_files) so that keys greater than index are shifted down by one.
        new_editors = {}
        new_tab_labels = {}
        for old_idx in sorted(self.editors.keys()):
            if old_idx < index:
                new_editors[old_idx] = self.editors[old_idx]
            elif old_idx > index:
                new_editors[old_idx - 1] = self.editors[old_idx]
        self.editors = new_editors
        for idx, editor in self.editors.items():
            editor.tab_index = idx
        for old_idx in sorted(self.tab_labels.keys()):
            if old_idx < index:
                new_tab_labels[old_idx] = self.tab_labels[old_idx]
            elif old_idx > index:
                new_tab_labels[old_idx - 1] = self.tab_labels[old_idx]
        self.tab_labels = new_tab_labels

        new_tab_widgets = {}
        for old_idx in sorted(self.tab_widgets.keys()):
            if old_idx < index:
                new_tab_widgets[old_idx] = self.tab_widgets[old_idx]
            elif old_idx > index:
                new_tab_widgets[old_idx - 1] = self.tab_widgets[old_idx]
        self.tab_widgets = new_tab_widgets

        new_metadata = {}
        for old_idx in sorted(self.tab_metadata.keys()):
            if old_idx < index:
                new_metadata[old_idx] = self.tab_metadata[old_idx]
            elif old_idx > index:
                new_metadata[old_idx - 1] = self.tab_metadata[old_idx]
        self.tab_metadata = new_metadata

        self.reconnect_close_buttons()
        current_index = self.currentIndex()
        current_tab_type = self.tab_metadata.get(current_index, {}).get("type", "text")
        if current_tab_type == "pdf" and current_index in self.tab_widgets:
            self.ui.show_document_widget(self.tab_widgets[current_index])
        elif current_index in self.editors:
            self.ui.show_editor_host()
            self.ui.plainTextEdit.switch_text_edit(self.editors[current_index])
            self.editors[current_index].textChangedWithIndex.disconnect(self.mark_tab_unsaved)
            self.editors[current_index].textChangedWithIndex.connect(self.mark_tab_unsaved)
        elif len(self.editors) > 0:
            first_valid = next(iter(self.editors.values()))
            self.ui.show_editor_host()
            self.ui.plainTextEdit.switch_text_edit(first_valid)
            first_valid.textChangedWithIndex.disconnect(self.mark_tab_unsaved)
            first_valid.textChangedWithIndex.connect(self.mark_tab_unsaved)
        else:
            self.ui.plainTextEdit.hide_editor()

    def tab_moved(self, from_index, to_index): 
        if (from_index < len(self.opened_files) and to_index < len(self.opened_files)):
             aux = self.opened_files[from_index]
             self.opened_files[from_index] = self.opened_files[to_index]
             self.opened_files[to_index] = aux
        if (from_index in self.editors and to_index in self.editors):
             aux_editor = self.editors[from_index]
             self.editors[from_index] = self.editors[to_index]
             self.editors[to_index] = aux_editor
        if (from_index in self.tab_widgets and to_index in self.tab_widgets):
             aux_widget = self.tab_widgets[from_index]
             self.tab_widgets[from_index] = self.tab_widgets[to_index]
             self.tab_widgets[to_index] = aux_widget
        if (from_index in self.tab_metadata and to_index in self.tab_metadata):
             aux_meta = self.tab_metadata[from_index]
             self.tab_metadata[from_index] = self.tab_metadata[to_index]
             self.tab_metadata[to_index] = aux_meta
        if (hasattr(self, 'tab_labels') and from_index in self.tab_labels and to_index in self.tab_labels):
             aux_label = self.tab_labels[from_index]
             self.tab_labels[from_index] = self.tab_labels[to_index]
             self.tab_labels[to_index] = aux_label
        for idx, editor in self.editors.items():
            editor.tab_index = idx
        self.reconnect_close_buttons()

    def tab_switch(self, index):
        tab_type = self.tab_metadata.get(index, {}).get("type", "text")
        if tab_type == "pdf":
            if index in self.tab_widgets:
                self.ui.show_document_widget(self.tab_widgets[index])
            self.setCurrentIndex(index)
            self.update_tab_styles()
            return
        if index in self.editors:
            self.ui.show_editor_host()
            self.ui.plainTextEdit.switch_text_edit(self.editors[index])
            self.setCurrentIndex(index)
            self.editors[index].tab_index = index
            
            # Update status bar when switching tabs
            file_path = self.opened_files[index] if index < len(self.opened_files) else None
            if hasattr(self.ui, 'update_status_bar_for_file'):
                content = self.editors[index].toPlainText() if index in self.editors else None
                self.ui.update_status_bar_for_file(file_path, content)
            if hasattr(self.ui, 'reconnect_status_bar_signals'):
                self.ui.reconnect_status_bar_signals()
        # Update visual indication of selected tab
        self.update_tab_styles()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        index = self.tabAt(event.pos())
        if index != -1:
            self.tabClicked.emit(index)

class Terminal(QPlainTextEdit):
    def __init__(self, parent=None, ui = None):
        super(Terminal, self).__init__(parent)
        self.ui = ui
        self.setReadOnly(False)
        self.setObjectName("terminal")
        self.setMinimumHeight(100)      
        self.process = QProcess()
        self.process.readyReadStandardOutput.connect(self.display_output)
        self.process.readyReadStandardError.connect(self.display_error)
        self.current_directory = QDir.currentPath()
        self.update_terminal_prompt()

    def update_terminal_prompt(self):
        self.appendPlainText(f"{self.current_directory}> ")

    def execute_command(self, command):
        if command.strip():
            self.appendPlainText(f"> {command}")
            if command == "clear":
                self.clear()
                self.update_terminal_prompt()
                return
            if command.startswith("cd "):
                new_dir = command[3:].strip()
                if os.path.isdir(new_dir):
                    self.current_directory = os.path.abspath(new_dir)
                    self.update_terminal_prompt()
                else:
                    self.appendPlainText(f"The system cannot find the path specified: {new_dir}")
                return
            self.process.setWorkingDirectory(self.current_directory)
            if QSysInfo.productType() == "windows":
                self.process.start("cmd.exe", ["/c", command])
            else:
                self.process.start("/bin/bash", ["-c", command])

    def display_output(self):
        output = self.process.readAllStandardOutput().data().decode()
        self.appendPlainText(output)
        self.update_terminal_prompt()

    def display_error(self):
        error = self.process.readAllStandardError().data().decode()
        self.appendPlainText(error)
        self.update_terminal_prompt()
    
    def handle_event(self, event):
        if event.type() == QEvent.KeyPress:
            if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
                cursor = self.textCursor()
                cursor.movePosition(QTextCursor.StartOfBlock, QTextCursor.KeepAnchor)
                command = cursor.selectedText().strip()
                if command.startswith(f"{self.current_directory}> "):
                    command = command[len(f"{self.current_directory}> "):]
                print(command)
                self.execute_command(command)
                return True    