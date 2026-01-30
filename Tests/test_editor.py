import pytest
from PyQt5.QtGui import QTextCursor
from unittest.mock import MagicMock

from App.Widgets.editor import Editor
from PyQt5.QtWidgets import QApplication
import time

@pytest.fixture
def editor(qtbot):
    ed = Editor()
    qtbot.addWidget(ed)
    ed.show()
    return ed

def test_editor_init(editor:Editor):
    assert editor.text_edit is not None
    assert editor.line_number_widget is not None
    assert editor.Lsp is not None
    assert editor.completion_popup is not None
    assert editor.highlighter is not None

def test_cursor_position_changed(editor:Editor, qtbot):
    editor.text_edit.setPlainText("Hello\nWorld")
    editor.text_edit.move_cursor_to(2, 3)

    with qtbot.waitSignal(editor.cursorPositionChanged) as blocker:
        editor.text_edit.emit_cursor_position()
    
    assert blocker.args == [2,3]

def test_selection_change(editor:Editor, qtbot):
    testString = "HelloWorld"
    editor.text_edit.setPlainText(testString)
    
    cursor = editor.text_edit.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(len(testString), QTextCursor.MoveMode.KeepAnchor)
    editor.text_edit.setTextCursor(cursor)

    with qtbot.waitSignal(editor.selectionChanged) as blocker:
        editor.text_edit.emit_selection_info()
    
    assert blocker.args[0] == len(testString)

def test_comment_line(editor:Editor):
    editor.text_edit.setPlainText("int x = 6;")
    editor.text_edit.move_cursor_to(0,0)
    editor.comment_line_or_selection()
    assert editor.text_edit.toPlainText() == "//int x = 6;"
    
def test_uncomment_line(editor:Editor):
    editor.text_edit.setPlainText("//int x = 6;")
    editor.text_edit.move_cursor_to(0,0)
    editor.comment_line_or_selection()
    assert editor.text_edit.toPlainText() == "int x = 6;"

def test_comment_multiple_lines(editor:Editor):
    editor.text_edit.setPlainText("Hello\nWorld\n!");
    cursor = editor.text_edit.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(11, cursor.KeepAnchor)
    editor.text_edit.setTextCursor(cursor)

    editor.comment_line_or_selection()
    
    assert editor.text_edit.toPlainText() == "//Hello\n//World\n!";

def test_uncomment_multiple_lines(editor:Editor):
    editor.text_edit.setPlainText("//Hello\n//World\n!");
    cursor = editor.text_edit.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(15, cursor.KeepAnchor)
    editor.text_edit.setTextCursor(cursor)

    editor.comment_line_or_selection()
    
    assert editor.text_edit.toPlainText() == "Hello\nWorld\n!";

def test_text_change_call(editor:Editor, qtbot):
    editor.Lsp.text_change = MagicMock()
    qtbot.keyClicks(editor.text_edit, "abc")
    assert editor.Lsp.text_change.called

def test_hover_call(editor:Editor, qtbot):
    editor.Lsp.send_request = MagicMock()

    editor.text_edit.setPlainText("int x;")
    
    cursor = editor.text_edit.textCursor()

    block = editor.text_edit.document().findBlockByNumber(0)
    cursor.setPosition(block.position()+4);

    rectangle = editor.text_edit.cursorRect(cursor)

    editor.last_hover = rectangle.center()

    editor.show_hover()

    assert editor.Lsp.send_request.called

def test_format_code(editor:Editor):
    editor.text_edit.setPlainText("int main(){int x=2; int y=2;}")

    editor.format_code()

    while editor._format_thread.isRunning():
        QApplication.processEvents()
        time.sleep(0.01)

    print(editor.text_edit.toPlainText())
    assert editor.text_edit.toPlainText() == "int main() {\n  int x = 2;\n  int y = 2;\n}"