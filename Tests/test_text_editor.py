import pytest
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QTextCursor

from App.Widgets.editor import TextEditor



@pytest.fixture
def editor(qtbot):
    ed = TextEditor(tab_index=3)
    qtbot.addWidget(ed)
    ed.show()
    return ed



def test_handle_text_changed_Unsaved(editor : TextEditor, qtbot):
    with qtbot.waitSignal(editor.textChangedWithIndex) as blocker:
        editor.setPlainText("hello")
    
    assert editor.saved is False
    assert blocker.args == [3]

def test_handle_text_changed_Saved(editor : TextEditor, qtbot):
    editor.ignore_text_changed = True
    editor.setPlainText("hello")
    assert editor.saved is True

def test_move_cursor_to_InRangePosition(editor: TextEditor, qtbot):
    editor.setPlainText("Hello\nWorld")
    editor.move_cursor_to(2, 3)

    cursor = editor.textCursor()

    line = cursor.blockNumber()
    column = cursor.positionInBlock()
    
    assert line + 1 == 2
    assert column + 1 == 3

def test_move_cursor_to_OutOfRange(editor:TextEditor, qtbot):
    editor.setPlainText("Hello\nWorld")
    editor.move_cursor_to(-1, -20)

    cursor = editor.textCursor()

    assert cursor.blockNumber() == 0 
    assert cursor.positionInBlock() == 0

    editor.move_cursor_to(1000, 1000)
    cursor = editor.textCursor()

    assert cursor.blockNumber() == 1 # ultima linie
    assert cursor.positionInBlock() == 5 # ultima coloana

def test_emit_cursor_position(editor:TextEditor, qtbot):
    editor.setPlainText("Hello\nWorld")
    
    editor.move_cursor_to(2,3)


    with qtbot.waitSignal(editor.cursorPositionChangedSignal) as blocker:
        editor.emit_cursor_position()

    assert blocker.args == [2,3]

def test_emit_selection_info(editor:TextEditor, qtbot):
    testString = "HelloWorld"
    editor.setPlainText(testString)
    
    cursor = editor.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(len(testString), QTextCursor.MoveMode.KeepAnchor)
    editor.setTextCursor(cursor)

    with qtbot.waitSignal(editor.selectionChangedSignal) as blocker:
        editor.emit_selection_info()
    
    assert blocker.args[0] == len(testString)


def test_keyPressEvent_KeyChanged(editor:TextEditor, qtbot):
    editor.up_to_date = True

    qtbot.keyPress(editor, Qt.Key.Key_X)

    assert editor.up_to_date == False

def test_keyPressEvent_ArrowNotChanged(editor: TextEditor, qtbot):
    editor.up_to_date = True

    qtbot.keyPress(editor, Qt.Key.Key_Up)

    assert editor.up_to_date == True