
from PyQt5.QtWidgets import QListWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QTextCursor
from Utils.Styles.Utils import COMPLETION_POPUP_STYLE


class CompletionPopup(QListWidget):

    def __init__(self, parent=None):

        super().__init__(parent)
        self.parent = parent
        self.setWindowFlag(Qt.ToolTip)
        self.setFocusPolicy(Qt.NoFocus)
        self.setMaximumHeight(100)
        self.setMaximumWidth(300)
        self.hide()
        
        self.itemClicked.connect(self.insert_completion)
        
        self.completion_words = []
        
        self._apply_style()
    
    def _apply_style(self):
        self.setStyleSheet(COMPLETION_POPUP_STYLE)
    
    def insert_completion(self, item):
        completion = item.text()
        
        cursor = self.parent.text_edit.textCursor()
        cursor.select(QTextCursor.WordUnderCursor)
        cursor.removeSelectedText()
        cursor.insertText(completion)
        
        self.hide()
    
    def show_completions(self):

        cursor = self.parent.text_edit.cursorRect()
        cursor_global_coordinates = self.parent.text_edit.mapToGlobal(cursor.bottomLeft())
        cursor_local_coordinates = self.parent.container.mapFromGlobal(cursor_global_coordinates)
        self.move(cursor_local_coordinates.x(), cursor_local_coordinates.y() + 5)
        
        cursor = self.parent.text_edit.textCursor()
        cursor.select(QTextCursor.WordUnderCursor)
        word = cursor.selectedText().strip()
        
        if len(word) == 0:
            self.hide()
            return
        
        good_completions = [
            comp for comp in self.completion_words if comp.startswith(word)
        ]
        
        if good_completions:
            self.clear()
            self.addItems(good_completions)
            self.show()
            self.setCurrentRow(0)
        else:
            self.hide()
    
    def set_completion_words(self, words: list):

        self.completion_words = words or []


# Alias for backward compatibility
Completion_Popup = CompletionPopup
