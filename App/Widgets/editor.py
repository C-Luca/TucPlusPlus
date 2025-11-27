from PyQt5.QtWidgets import  QApplication, QPlainTextEdit, QWidget, QVBoxLayout, QListWidget,QHBoxLayout,QTextEdit, QToolTip, QShortcut
from PyQt5.QtCore import Qt, QTimer, QSize, pyqtSignal, QEvent,QRect, QSize
from PyQt5.QtGui import QTextCursor
from PyQt5.QtGui import QKeySequence,QPainter, QColor, QTextFormat 
import os, sys, subprocess

from Utils.LSP import requests, logger
from Utils.LSP.LspProcess import LspProcess
from Highlighter.highlighter import cPlusPlusHighlighter
from Utils.Styles.Utils import EDITOR_STYLE,COMPLETION_POPUP_STYLE, EDITOR_FONT_SIZE


Log = logger.Logger("lsp.log")

class TextEditor(QPlainTextEdit):
    
    textChangedWithIndex = pyqtSignal(int)
    
    def __init__(self, file_path = None, tab_index=None):
        super().__init__()
        self.file_path = file_path
        self.saved = True  # Start as saved
        self.up_to_date = True
        self.tab_index = tab_index
        self.ignore_text_changed = False
        self.textChanged.connect(self.handle_text_changed)  # Connect to textChanged signal


        self.font_size = EDITOR_FONT_SIZE
        self.background_color = "#23272b"
        self.font_family = self.font().family()  # Get the default font family
        self.apply_style()

    def handle_text_changed(self):
        if self.ignore_text_changed:
            return
        self.saved = False  # Mark as unsaved when text changes
        if self.tab_index is not None:
            self.textChangedWithIndex.emit(self.tab_index)

    def readContent(self):
        if self.file_path and os.path.exists(self.file_path):
            with open(self.file_path, 'r') as file:
                content = file.read()
                return content
        return "Nope, nothing here"
    
    def insert_multiple_line_comment(self):
        cursor = self.textCursor()
        comment_block = "\n/*\n\n*/\n"
        cursor.insertText(comment_block)
        # Move cursor between the newlines for convenience
        cursor.movePosition(QTextCursor.PreviousBlock)
        self.setTextCursor(cursor)
        
    def keyPressEvent(self, e):
        super().keyPressEvent(e)
        # We don't need to emit textChangedWithIndex here anymore since we're using textChanged signal
        if e.key() != Qt.Key.Key_Down and e.key() != Qt.Key.Key_Up and e.key() != Qt.Key.Key_Right and e.key() != Qt.Key.Key_Left:
            self.up_to_date = False

    def apply_style(self):
        if self.font_size is not None:
            font = self.font()
            font.setPointSize(self.font_size)
            self.setFont(font)

        # if self.background_color is not None:
        #     self.setStyleSheet(style.EDITOR_STYLE+ f"background-color: {self.background_color};")
        bg = getattr(self, "background_color", "#23272b")
        fg = getattr(self, "font_color", "#ffffff")
        self.setStyleSheet(EDITOR_STYLE + f"background-color: {bg}; color: {fg};")
        if self.font_family is not None:
            font = self.font()
            font.setFamily(self.font_family)
            self.setFont(font)

    def show(self):
        super().show()

        self.apply_style()
        self.update()  # Refresh the editor to apply changes
 
class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)

class Editor(QWidget):

    def __init__(self, text_edit = None):
        super().__init__()
        self.setObjectName("editorContainer")
        self.setStyleSheet("border: none; background: #344955;")

        self.current_file_name = None
        self.current_file_path = None
        self.text_edit = text_edit if text_edit else TextEditor()
        self.container = self

        self.lineNumberArea = LineNumberArea(self)
        #self.update_line_number_area_width(0)
        self.text_edit.blockCountChanged.connect(self.update_line_number_area_width)
        self.text_edit.updateRequest.connect(self.update_line_number_area)
        self.text_edit.cursorPositionChanged.connect(self.highlight_current_line) 
        self.text_edit.textChanged.connect(self.on_text_changed)
        self.update_line_number_area_width(0)
        self.highlight_current_line()
        cr = self.text_edit.contentsRect()
        self.lineNumberArea.setGeometry(cr.left(), cr.top(), self.line_number_area_width(), cr.height())
        self.lineNumberArea.setFont(self.text_edit.font())
        self.lineNumberArea.update()
        self.lineNumberArea.show()
        self.setup_layout()
        self.text_edit.setCursorWidth(0)  # Elimină linia de cursor

        
        self.text_edit.keyPressEvent = self.keyPressEvent
        self.setup_lsp()
        self.setup_completions()
        self.setup_hover()
        self.set_highlighter()
        self.lineNumberArea.show()

    def setup_hover(self):

        self.text_edit.setAttribute(Qt.WA_Hover, True)
        self.text_edit.viewport().setAttribute(Qt.WA_Hover, True)

        
        self.text_edit.setMouseTracking(True)
        self.text_edit.viewport().installEventFilter(self)

        self.hover_timer = QTimer(self)
        self.hover_timer.setSingleShot(True)
        self.hover_timer.timeout.connect(self.show_hover)

        self.last_hover = None
        QToolTip.setFont(self.text_edit.font())

    def on_text_changed(self):
        # recompute gutter width and repaint immediately (real-time update)
        self.update_line_number_area_width(0)
        self.lineNumberArea.update()
        # ensure viewport repaints as well
        try:
            self.text_edit.viewport().update()
        except Exception:
            pass

    def line_number_area_width(self):
        # Use document().blockCount() and horizontalAdvance for accurate width
        total_lines = max(1, self.text_edit.document().blockCount())
        digits = len(str(total_lines))
        char_width = self.text_edit.fontMetrics().horizontalAdvance('9')
        # computed width for digits + padding
        computed = 6 + char_width * digits
        # enforce a minimum (or use a fixed value). Adjust MIN_GUTTER to taste.
        MIN_GUTTER = 120
        return max(computed, MIN_GUTTER)

    def update_line_number_area_width(self, _):
               # compute width (respects MIN_GUTTER) and apply to text edit/gutter
        width = self.line_number_area_width()
        self.text_edit.setViewportMargins(width, 0, 0, 0)
        # ensure the gutter widget itself has the computed width so multi-digit numbers aren't clipped
        try:
            self.lineNumberArea.setFixedWidth(width)
            self.lineNumberArea.update()
        except Exception:
            pass
        #self.text_edit.setViewportMargins(self.line_number_area_width(), 0, 0, 0)
        #self.text_edit.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.lineNumberArea.scroll(0, dy)
        else:
            self.lineNumberArea.update(0, rect.y(), self.lineNumberArea.width(), rect.height())
        if rect.contains(self.text_edit.viewport().rect()):
            self.update_line_number_area_width(0)

    def highlight_current_line(self):
        extraSelections = []
        if not self.text_edit.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            lineColor = QColor("#2C313C")
            selection.format.setBackground(lineColor)
            selection.format.setProperty(QTextFormat.FullWidthSelection, True)
            selection.cursor = self.text_edit.textCursor()
            selection.cursor.clearSelection()
            extraSelections.append(selection)
        self.text_edit.setExtraSelections(extraSelections)
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.text_edit.contentsRect()
        self.lineNumberArea.setGeometry(cr.left(), cr.top(), self.line_number_area_width(), cr.height())

    def line_number_area_paint_event(self, event):
        # painter = QPainter(self.lineNumberArea)
        # painter.fillRect(event.rect(), QColor("#23272b"))
        # block = self.text_edit.firstVisibleBlock()
        # blockNumber = block.blockNumber()
        # top = self.text_edit.blockBoundingGeometry(block).translated(self.text_edit.contentOffset()).top()
        # bottom = top + self.text_edit.blockBoundingRect(block).height()
        # fm = self.text_edit.fontMetrics()
        # while block.isValid() and top <= event.rect().bottom():
        #     if block.isVisible() and bottom >= event.rect().top():
        #         number = str(blockNumber + 1)
        #         painter.setPen(QColor("#78A083"))
        #         painter.drawText(0, int(top), self.lineNumberArea.width() - 4, fm.height(),
        #                          Qt.AlignRight, number)
        #     block = block.next()
        #     top = bottom
        #     bottom = top + self.text_edit.blockBoundingRect(block).height()
        #     blockNumber += 1
        # painter.end()
        painter = QPainter(self.lineNumberArea)
        painter.fillRect(event.rect(), QColor("#23272b"))
        fm = self.text_edit.fontMetrics()
        # iterate visible blocks and paint their line numbers using explicit coordinates
        block = self.text_edit.firstVisibleBlock()
        blockNumber = block.blockNumber()
        top = self.text_edit.blockBoundingGeometry(block).translated(self.text_edit.contentOffset()).top()
        bottom = top + self.text_edit.blockBoundingRect(block).height()
        # draw each visible block's number
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(blockNumber + 1)
                painter.setPen(QColor("#78A083"))
                # compute x,y so the full number is visible (no clipping)
                text_width = fm.horizontalAdvance(number)
                x = max(2, self.lineNumberArea.width() - 4 - text_width)
                # baseline y: top + ascent so digits align vertically with the line
                y = int(top + fm.ascent())
                painter.drawText(x, y, number)
            # advance to next block
            block = block.next()
            top = bottom
            bottom = top + self.text_edit.blockBoundingRect(block).height()
            blockNumber += 1
        painter.end()
    
    def setup_completions(self):

        self.completion_words = []
        self.completion_popup = Completion_Popup(self)
        self.completion_popup.hide()
        self.layout.addWidget(self.completion_popup)

    def setup_lsp(self):
        self.Lsp = LspProcess(self)
        self.Lsp.initialize_lsp()

    def setup_layout(self):

        # self.container = QWidget()
        # self.layout = QVBoxLayout(self.container)
        # self.layout.setContentsMargins(0, 0, 0, 0)
        # self.layout.addWidget(self.text_edit)
        # self.container.setLayout(self.layout)
        # self.setLayout(self.layout)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # embed line number area + text editor horizontally
        layout.addWidget(self.lineNumberArea)
        layout.addWidget(self.text_edit)
        self.layout = layout
        self.setLayout(layout)


    def show_hover(self):
       

        cursor = self.text_edit.cursorForPosition(self.last_hover)
        cursor.select(QTextCursor.WordUnderCursor)
        word = cursor.selectedText().strip()
        print(word)
        for error in self.highlighter.errors:
            if error.line == cursor.blockNumber() and error.column_start <= cursor.columnNumber() <= error.column_end:
                QToolTip.showText(self.text_edit.mapToGlobal(self.last_hover), error.message, self.text_edit)
                return

        if len(word) != 0:
            hover_request = requests.Requests().getHoverRequest(self.Lsp.temp_file_uri, cursor.blockNumber(), cursor.columnNumber())
            self.Lsp.send_request(hover_request)

    def set_highlighter(self):
        self.highlighter = cPlusPlusHighlighter(self, self.text_edit.document())

    def eventFilter(self, source, event):
        if source == self.text_edit.viewport() :
            if event.type() == QEvent.HoverMove:
                if not self.isActiveWindow():
                    QToolTip.hideText()
                    self.hover_timer.stop()
                    return True

                current_position = event.pos()
                if self.last_hover != current_position:
                    QToolTip.hideText()
                    self.hover_timer.stop()
                    self.last_hover = current_position
                    self.hover_timer.start(1000)

                return True
            
            elif event.type() == event.HoverLeave:
                QToolTip.hideText()
                self.hover_timer.stop()
                return True
        elif event.type() == event.WindowDeactivate:
            QToolTip.hideText()
            self.hover_timer.stop()
        elif event.type() == event.WindowActivate:
            self.hover_timer.start(1000)
        return super().eventFilter(source, event)

    def showHover(self, hover_text):
        QToolTip.showText(self.text_edit.mapToGlobal(self.last_hover), hover_text, self.text_edit)

    def keyPressEvent(self, event):

        if event.key() != Qt.Key.Key_Down and event.key() != Qt.Key.Key_Up and event.key() != Qt.Key.Key_Right and event.key() != Qt.Key.Key_Left:
            self.Lsp.text_change()

        if self.completion_popup.isVisible():
            if event.key() == Qt.Key_Tab or event.key() == Qt.Key_Return:
                if self.completion_popup.currentItem():
                    self.completion_popup.insert_completion(self.completion_popup.currentItem())
                return
            elif event.key() == Qt.Key_Escape:
                self.completion_popup.hide()
                return
            elif event.key() == Qt.Key_Down:
                if self.completion_popup.currentRow() < self.completion_popup.count() - 1:
                    self.completion_popup.setCurrentRow(self.completion_popup.currentRow() + 1)
                return
            elif event.key() == Qt.Key_Up:
                if self.completion_popup.currentRow() > 0:
                    self.completion_popup.setCurrentRow(self.completion_popup.currentRow() - 1)
                return
            elif event.key() == Qt.Key_Space:
                self.completion_popup.hide()
        else:
            if event.key() == Qt.Key_Tab:
                cursor = self.text_edit.textCursor()
                start_selection = cursor.selectionStart()
                end_selection = cursor.selectionEnd()

                start_cursor = QTextCursor(self.text_edit.document())
                start_cursor.setPosition(start_selection)
                end_cursor = QTextCursor(self.text_edit.document())
                end_cursor.setPosition(end_selection)

                if start_cursor.blockNumber() != end_cursor.blockNumber():
                    cursor.beginEditBlock()
                    for number in range(start_cursor.blockNumber(), end_cursor.blockNumber()+1):
                        line = self.text_edit.document().findBlockByNumber(number).text()
                        new_line = "\n\t" + line
                        block_cursor = QTextCursor(self.text_edit.document().findBlockByNumber(number))
                        block_cursor.select(QTextCursor.BlockUnderCursor)
                        # print(block_cursor.selectedText())
                        block_cursor.removeSelectedText()
                        block_cursor.insertText(new_line)
                    cursor.endEditBlock()
                else:   
                    cursor.insertText("   ")
                return



        super().keyPressEvent(event)
        super(TextEditor, self.text_edit).keyPressEvent(event)


        triggered_char = ['.', '>', '-', '<']
        triggered_keys = [Qt.Key_Backspace]
        if event.text().isalnum() or event.text() in triggered_char or event.key() in triggered_keys:
            self.Lsp.get_completion()
        
        self.Lsp.sync_document()

    def hide_editor(self):
        self.text_edit.hide()
        self.hide()

    def show_editor(self):
        self.text_edit.show()
        self.show()

    def switch_text_edit(self, textedit):
        if textedit is None:
            return
        
        if self.text_edit is not None:
            self.layout.removeWidget(self.text_edit)
            self.text_edit.hide()

        textedit.ignore_text_changed = True
        self.text_edit = textedit
        self.layout.addWidget(self.text_edit)
        self.text_edit.show()
        self.set_highlighter()
        self.Lsp.rewrite_temp_file()
        self.text_edit.keyPressEvent = self.keyPressEvent
        self.text_edit.setMouseTracking(True)
        self.text_edit.viewport().installEventFilter(self)
        self.setup_hover()

        self.Lsp.shutdown()
        self.setup_lsp()

        # self.text_edit.setStyleSheet(style.EDITOR_STYLE)
        # font = self.text_edit.font()
        # font.setPointSize(style.EDITOR_FONT_SIZE)
        # self.text_edit.setFont(font)

        self.text_edit.ignore_text_changed = False
    
        self.text_edit.apply_style()

    def format_code(self):
        code = self.text_edit.toPlainText()
        clang_format_path = "./LLVM/bin/clang-format.exe"
        try:
            # Run clang-format as a subprocess
            proc = subprocess.run(
                [clang_format_path],
                input=code.encode("utf-8"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            formatted_code = proc.stdout.decode("utf-8")
            self.text_edit.setPlainText(formatted_code)
        except Exception as e:
            print("Formatting failed:", e)       
           
    def insert_multiple_line_comment(self):
        cursor = self.text_edit.textCursor()
        doc = self.text_edit.document()

        # If no selection, select the current line
        if not cursor.hasSelection():
            cursor.select(QTextCursor.LineUnderCursor)

        start = cursor.selectionStart()
        end = cursor.selectionEnd()

        # Expand selection to full lines
        start_block = doc.findBlock(start)
        end_block = doc.findBlock(end)
        if end_block.position() == end:
            end_block = end_block.previous()

        # Collect all lines in the selection
        blocks = []
        block = start_block
        while True:
            blocks.append(block)
            if block == end_block:
                break
            block = block.next()

        lines = [block.text() for block in blocks]
        comment_block = "\n".join(lines)

        # Prepare the block comment with extra newlines before and after
        # This will insert 2 empty lines before and after the block comment
        new_text = "\n\n/*\n\n*/\n\n" + comment_block

        # Replace the selected lines with the block comment and push the text down
        cursor.beginEditBlock()
        cursor.setPosition(start_block.position())
        cursor.setPosition(end_block.position() + end_block.length() - 1, QTextCursor.KeepAnchor)
        cursor.removeSelectedText()
        cursor.insertText(new_text)
        cursor.endEditBlock()
        self.text_edit.setTextCursor(cursor)
        
    def comment_line_or_selection(self):
        """Toggle comment on the current line or all selected lines."""
        cursor = self.text_edit.textCursor()
        doc = self.text_edit.document()

        # If no selection, select the current line
        if not cursor.hasSelection():
            cursor.select(QTextCursor.LineUnderCursor)

        start = cursor.selectionStart()
        end = cursor.selectionEnd()

        # Expand selection to full lines
        start_block = doc.findBlock(start)
        end_block = doc.findBlock(end)
        # If selection ends at the start of a block, don't include that block
        if end_block.position() == end:
            end_block = end_block.previous()

        # Collect all lines in the selection
        blocks = []
        block = start_block
        while True:
            blocks.append(block)
            if block == end_block:
                break
            block = block.next()

        lines = [block.text() for block in blocks]
        comment_block= "\n".join(lines)

        # Decide to comment or uncomment
        if all(line.strip().startswith("//") for line in lines if line.strip()):
            # Uncomment
            new_lines = [line.replace("//", "", 1) if line.strip().startswith("//") else line for line in lines]
        elif comment_block.strip().startswith("/*") and comment_block.strip().endswith("*/"):
            new_lines = [line.replace("/*", "", 1).replace("*/", "", 1) for line in lines]
        else:
            # Comment
            new_lines = ["//" + line if line.strip() else line for line in lines]

        # Replace the selected lines with new_lines
        cursor.beginEditBlock()
        # Select from start of first block to end of last block
        cursor.setPosition(start_block.position())
        cursor.setPosition(end_block.position() + end_block.length() - 1, QTextCursor.KeepAnchor)
        cursor.removeSelectedText()
        cursor.insertText('\n'.join(new_lines))
        cursor.endEditBlock()
        self.text_edit.setTextCursor(cursor)

class Completion_Popup(QListWidget):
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
        
        self.setCss()

    def setCss(self):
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
        # cursor_local_coordinates = self.parent.container.mapFromGlobal(cursor_global_coordinates)
        container = getattr(self.parent, "container", self.parent)
        cursor_local_coordinates = container.mapFromGlobal(cursor_global_coordinates)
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

class Utility_Functions:

    def undo(editor):
        editor.text_edit.undo()
    
    def redo(editor):
        editor.text_edit.redo()

    def cut(editor):
        editor.text_edit.cut()  

    def copy(editor):
        editor.text_edit.copy()

    def paste(editor):
        editor.text_edit.paste()

    def zoom_in(editor):
        editor.text_edit.zoomIn(1)

    def zoom_out(editor):
        editor.text_edit.zoomOut(1)

    def select_all(editor):
        editor.text_edit.selectAll()

if __name__ == "__main__":



    app = QApplication(sys.argv)

    texteditor1 = TextEditor()
    texteditor2 = TextEditor()

    editor = Editor(text_edit=texteditor1)
    editor.text_edit = texteditor1

    editor.showMaximized()
    editor.show()


    shortcut = QShortcut(QKeySequence("Ctrl+Tab"), editor)
    shortcut.activated.connect(lambda: editor.switch_text_edit(texteditor2))
    shortcut2 = QShortcut(QKeySequence("Ctrl+Shift+Tab"), editor)
    shortcut2.activated.connect(lambda: editor.switch_text_edit(texteditor1))



    sys.exit(app.exec_())
