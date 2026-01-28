from PyQt5.QtWidgets import  QApplication, QPlainTextEdit, QWidget, QVBoxLayout, QListWidget, QToolTip, QShortcut, QSplitter, QSizePolicy
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QEvent
from PyQt5.QtGui import QTextCursor
from PyQt5.QtGui import QKeySequence
import os, sys, subprocess

from Utils.LSP import requests, logger
from Utils.LSP.LspProcess import LspProcess
from Highlighter.highlighter import cPlusPlusHighlighter
from Utils.Styles.Utils import EDITOR_STYLE,COMPLETION_POPUP_STYLE, EDITOR_FONT_SIZE
from App.Widgets.LineNumberWidget import LineNumberWidget
from Highlighter.theme import ThemeManager
from App.Widgets.InfoWidget import SymbolTree, VerticalCollapsibleWidget


Log = logger.Logger("lsp.log")


class FoldableRange:
    folded = False;
    def __init__(self, linestart=-1, lineend=-1, editor= None):
        self.linestart = linestart
        self.lineend = lineend

        if editor is None:
            return
        doc = editor.document()

        start_block = doc.findBlockByNumber(linestart-1)
        start_text = start_block.text()
        self.startcursor = QTextCursor(start_block)
        if '{' in start_text:
            self.startcursor.movePosition(
                QTextCursor.Right, 
                QTextCursor.MoveAnchor, 
                start_text.index('{')
            )

        end_block = doc.findBlockByNumber(lineend-1)
        end_text = end_block.text()
        self.endcursor = QTextCursor(end_block)
        if '}' in end_text:
            self.endcursor.movePosition(
                QTextCursor.Right, 
                QTextCursor.MoveAnchor, 
                end_text.index('}')
            )

        self.folded = False



    def fold(self, editor):
        document = editor.document()
        block = document.findBlockByNumber(self.linestart)
        block = self.startcursor.block().next()
        endblock = self.endcursor.block()
        while block.isValid() and block.position() <= endblock.position():
            block.setVisible(False)
            block.setLineCount(0)
            
            line_number = block.blockNumber()

            if line_number not in editor.foldedLinesCount:
                editor.foldedLinesCount[line_number] = 0

            editor.foldedLinesCount[line_number] += 1 
        
            block = block.next()


        document.markContentsDirty(
            document.findBlockByNumber(self.linestart).position(),
            document.characterCount())
        
    def unfold(self, editor):
        document = editor.document()
        block = document.findBlockByNumber(self.linestart )
        block = self.startcursor.block().next()
        endblock = self.endcursor.block()
        while block.isValid() and block.position() <= endblock.position():
            line_number = block.blockNumber()

            if editor.foldedLinesCount.get(line_number, 0) > 0:
                editor.foldedLinesCount[line_number] -= 1 

            if editor.foldedLinesCount.get(line_number, 0) == 0:
                block.setVisible(True)

            block = block.next()

        document.markContentsDirty(
            document.findBlockByNumber(self.linestart).position(),
            document.characterCount()
        )

    def toggleFold(self, editor):
        if self.folded == False:
            self.fold(editor)
            self.folded = True
        else:
            self.unfold(editor)
            self.folded = False

        




class TextEditor(QPlainTextEdit):
    
    foldedLinesCount = {} 

    textChangedWithIndex = pyqtSignal(int)
    cursorPositionChangedSignal = pyqtSignal(int, int)  # line, column
    selectionChangedSignal = pyqtSignal(int)  # character count


    foldableRanges = {}
    allFolds = []
    def __init__(self, file_path = None, tab_index=None):
        super().__init__()
        self.file_path = file_path
        self.saved = True  # Start as saved
        self.up_to_date = True
        self.tab_index = tab_index
        self.ignore_text_changed = False
        self.textChanged.connect(self.handle_text_changed)  # Connect to textChanged signal
        
        # Connect cursor position change signal
        self.cursorPositionChanged.connect(self.emit_cursor_position)
        self.selectionChanged.connect(self.emit_selection_info)

        self.font_size = EDITOR_FONT_SIZE
        self.background_color = "#23272b"
        self.font_family = self.font().family()  # Get the default font family
        self.apply_style()

    def handle_text_changed(self):
        if self.ignore_text_changed:
            return
        
        self.ignore_text_changed = True
        
        self.ignore_text_changed = False
        
        self.saved = False  # Mark as unsaved when text changes
        if self.tab_index is not None:
            self.textChangedWithIndex.emit(self.tab_index)

    def loadContent(self, content):
        self.setPlainText(content)
        self.saved = True  # Mark as saved after loading content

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

    folded =  False

    def update_folds(self):
        #Iau starile celor deja existente ca sa stiu daca le las deschise/inshise
        fold_states=[f.folded for f in self.allFolds]
        #Le deschid pe toate temporar ca sa nu am probleme
        for fold in self.allFolds:
            if fold.folded:
                fold.unfold(self)
        
        text=self.toPlainText()
        lines=text.splitlines()
        new_ranges={}
        stack=[]
        found_count=0
        self.allFolds = []
        self.foldableRanges = {}
        for i, line in enumerate(lines):
            if '{' in line:
                stack.append(i)
            if '}' in line and len(stack)>0:
                start_line=stack.pop()
                if i-start_line>=1:
                    new_fold=FoldableRange(start_line+1, i+1, self)
                    #E posibil sa fi existat deja si sa fi fost inchisa
                    self.allFolds.append(new_fold)
                    if found_count < len(fold_states):
                        if fold_states[found_count]:
                            new_fold.fold(self)
                            new_fold.folded=True

                    new_ranges[start_line+1]=new_fold
                    found_count+=1
        
        # self.foldableRanges=new_ranges
        # self.foldedLinesCount={}
    
    def keyPressEvent(self, e):
        # We don't need to emit textChangedWithIndex here anymore since we're using textChanged signalS
        super().keyPressEvent(e)
        

        if e.key() != Qt.Key.Key_Down and e.key() != Qt.Key.Key_Up and e.key() != Qt.Key.Key_Right and e.key() != Qt.Key.Key_Left:
            self.up_to_date = False

    def event(self, e):
        # when pressing  '}' 
        #       self.updateFolds()

        # if have deleted chars:
        #   if { or } in deleted chars:
        #       self.updateFolds()
        #Rewriting the function here:
        if e.type()== e.Type.KeyPress:
            if e.key() == Qt.Key.Key_BraceRight:
            # Let the character be typed first
                res = super().event(e)
                self.update_folds()
                print("Brace update")
                return res
            if e.key()==Qt.Key.Key_Alt:
                self.update_folds()
                print("Updated fold")
                return True
            if e.key() in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
                res = super().event(e)
                self.update_folds()
                return res
        return super().event(e)
        # if e.type() == e.KeyPress and e.key() == Qt.Key.Key_Alt:
        #     # self.foldableRanges[6].toggleFold(self)
        #     self.update_folds()
        #     print("Updated fold");
        # return super().event(e)

    def emit_cursor_position(self):
        cursor = self.textCursor()
        line = cursor.blockNumber() + 1  
        column = cursor.columnNumber() + 1  
        self.cursorPositionChangedSignal.emit(line, column)
        
    def emit_selection_info(self):
        cursor = self.textCursor()
        if cursor.hasSelection():
            selected_text = cursor.selectedText()
            char_count = len(selected_text.replace('\u2029', '\n'))
            self.selectionChangedSignal.emit(char_count)
        else:
            self.selectionChangedSignal.emit(0)

    def apply_style(self):

        self.setLineWrapMode(QPlainTextEdit.NoWrap)

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)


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
        self.update()  
 
    def move_cursor_to(self, line: int, column: int):
        cursor = self.textCursor()
        
        line = max(1, line)
        column = max(1, column)
        
        cursor.movePosition(cursor.Start)
        
        for _ in range(line - 1):
            if not cursor.movePosition(cursor.Down):
                break  
        
        cursor.movePosition(cursor.Right, cursor.MoveMode.MoveAnchor, column - 1)
        
        self.setTextCursor(cursor)
        
        block = cursor.block()
        block_number = block.blockNumber()
        scrollbar = self.verticalScrollBar()
        scrollbar.setValue(block_number)

    def add_fold(self, linestart, lineend):
        if lineend - linestart >= 1:
            self.foldableRanges[linestart] = FoldableRange(linestart, lineend)

class Editor(QWidget):

    cursorPositionChanged = pyqtSignal(int, int)  # line, column
    selectionChanged = pyqtSignal(int)  # character count

    def __init__(self, text_edit = None):
        super().__init__()
        self.setObjectName("plainTextEdit")
        self.setStyleSheet("border: none; background: #344955;")

        self.current_file_name = None
        self.current_file_path = None
        self.text_edit = text_edit if text_edit else TextEditor()

        self.text_edit.setCursorWidth(0)  # Elimină linia de cursor
        
        # Line number widget
        self.line_number_widget = None

        self.setup_layout()
        self.setup_line_numbers()
        self.text_edit.keyPressEvent = self.keyPressEvent
        self.setup_lsp()
        self.setup_completions()
        self.setup_hover()
        self.set_highlighter()
        
        
        # Connect text editor signals to editor signals
        self.text_edit.cursorPositionChangedSignal.connect(self.cursorPositionChanged.emit)
        self.text_edit.selectionChangedSignal.connect(self.selectionChanged.emit)

    def get_document_symbol_request(self):
        print("Getting document symbols...")
        self.Lsp.get_document_symbols()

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

    def setup_completions(self):

        self.completion_words = []
        self.completion_popup = Completion_Popup(self)
        self.completion_popup.hide()
        self.layout.addWidget(self.completion_popup)

    def setup_lsp(self):
        self.Lsp = LspProcess(self)
        self.Lsp.initialize_lsp()

    def setup_layout(self):
        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.editor_splitter = QSplitter(Qt.Horizontal)

        self.layout.addWidget(self.editor_splitter)

        self.container.setLayout(self.layout)
        self.setLayout(self.layout)

    def setup_line_numbers(self):
        self.line_number_widget = LineNumberWidget(self.text_edit)

        self.symbol_tree = SymbolTree(self)
        self.side_panel = VerticalCollapsibleWidget(
            content_widget=self.symbol_tree,
            editor=self
        )

        self.line_number_widget.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        self.text_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.side_panel.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)

        self.editor_splitter.addWidget(self.line_number_widget)
        self.editor_splitter.addWidget(self.text_edit)
        self.editor_splitter.addWidget(self.side_panel)

        self.editor_splitter.setSizes([50, 800, 20])  

    def show_hover(self):

        
        cursor = self.text_edit.cursorForPosition(self.last_hover)
        cursor.select(QTextCursor.WordUnderCursor)
        word = cursor.selectedText().strip()
        for error in self.highlighter.errors:
            if error.line == cursor.blockNumber() and error.column_start <= cursor.columnNumber() <= error.column_end:
                QToolTip.showText(self.text_edit.mapToGlobal(self.last_hover), error.message, self.text_edit)
                return

        if len(word) != 0:
            hover_request = requests.Requests().getHoverRequest(self.Lsp.temp_file_uri, cursor.blockNumber(), cursor.columnNumber())
            self.Lsp.send_request(hover_request)

    def set_highlighter(self):
        self.highlighter = cPlusPlusHighlighter(self, self.text_edit.document())
        try:
            self.theme_manager = ThemeManager(self.highlighter)
            # prefer persisted theme, fallback to monokai
            from PyQt5 import QtCore
            settings = QtCore.QSettings("Tuc", "CppIDE")
            theme = settings.value("theme", "monokai")
            self.theme_manager.set_theme(theme)
        except Exception as e:
            Log.log(f"Theme apply failed: {e}")

    def apply_theme(self, theme_name):
        try:
            if not hasattr(self, "theme_manager") or self.theme_manager is None:
                self.theme_manager = ThemeManager(self.highlighter)
            self.theme_manager.set_theme(theme_name)
            from PyQt5 import QtCore
            settings = QtCore.QSettings("Tuc", "CppIDE")
            settings.setValue("theme", theme_name)
        except Exception as e:
            Log.log(f"Failed to apply theme '{theme_name}': {e}")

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
            # Remove old editor from splitter
            self.editor_splitter.widget(1).setParent(None)  # assumes editor is 2nd widget
            self.text_edit.hide()

            if self.line_number_widget is not None:
                self.editor_splitter.widget(0).setParent(None)  # line number widget is first
                self.line_number_widget.hide()
                self.line_number_widget.deleteLater()

        textedit.ignore_text_changed = True
        self.text_edit = textedit
        
        # Setup new line number widget
        self.line_number_widget = LineNumberWidget(textedit)
        self.editor_splitter.insertWidget(0, self.line_number_widget)
        self.editor_splitter.insertWidget(1, textedit)
        
        # Reconnect signals
        self.text_edit.cursorPositionChangedSignal.connect(self.cursorPositionChanged.emit)
        self.text_edit.selectionChangedSignal.connect(self.selectionChanged.emit)
        
        self.text_edit.show()
        self.line_number_widget.show()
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
        
        # Emit initial cursor position
        self.text_edit.emit_cursor_position()
        self.text_edit.update_folds()

    def format_code(self):
        code = self.text_edit.toPlainText()
        clang_format_path = "./mingw64/bin/clang-format.exe"

        # import shutil
        # clang_format_path = shutil.which("clang-format")

        # if not clang_format_path:
            # print("clang-format not installed")
            # return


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

    def cleanup(self):
        if hasattr(self, "hover_timer") and self.hover_timer:
            self.hover_timer.stop()

        if hasattr(self, "Lsp") and self.Lsp:
            try:
                self.Lsp.shutdown()
            except Exception:
                pass
            self.Lsp = None

        if self.text_edit:
            try:
                self.text_edit.viewport().removeEventFilter(self)
            except Exception:
                pass

    def closeEvent(self, event):
        self.cleanup()
        super().closeEvent(event)
      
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

   