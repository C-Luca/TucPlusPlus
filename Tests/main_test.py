# python
import types
import pytest
import os
import sys
import types

# ensure project root is importable
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Provide a small stub module for `window` so importing main doesn't execute the real UI module
if "window" not in sys.modules:
    window_mod = types.ModuleType("window")
    class Ui_MainWindow:
        def setupUi(self, mw):
            return None
    window_mod.Ui_MainWindow = Ui_MainWindow
    # minimal placeholders that main may reference
    window_mod.Ui_MainWindow = Ui_MainWindow
    sys.modules["window"] = window_mod

# Stub PyQt5.QtGui.QTextCursor if PyQt5 not available / to avoid Qt requiring a display
if "PyQt5" not in sys.modules:
    pyqt5_mod = types.ModuleType("PyQt5")
    qtgui_mod = types.ModuleType("PyQt5.QtGui")
    # simple placeholder for QTextCursor constructor used in your tests
    class DummyQTextCursor:
        LineUnderCursor = 1
        StartOfBlock = 2
        EndOfBlock = 3
        KeepAnchor = 4
        def __init__(self, *args, **kwargs): pass
    qtgui_mod.QTextCursor = DummyQTextCursor
    pyqt5_mod.QtGui = qtgui_mod
    sys.modules["PyQt5"] = pyqt5_mod
    sys.modules["PyQt5.QtGui"] = qtgui_mod
# import functions to test (absolute import)
from main import insert_algorithm, get_current_editor, comment_line_or_selection, connect_to_action, intialize_shortcuts
import main

# --- Helper fake classes used across tests ---

class FakeSignal:
    def __init__(self):
        self._callbacks = []

    def connect(self, cb):
        self._callbacks.append(cb)

    def fire(self, *args, **kwargs):
        for cb in list(self._callbacks):
            cb(*args, **kwargs)

class FakeAction:
    def __init__(self):
        self.triggered = FakeSignal()

class FakeButton:
    def __init__(self):
        self.clicked = FakeSignal()
        self.text = ""
        self.tooltip = ""

    def setText(self, text):
        self.text = text

    def setToolTip(self, tip):
        self.tooltip = tip

class FakeCursor:
    def __init__(self, editor):
        self.editor = editor
        self._selected_range = None
        self._selected_text = ""
        self._has_selection = False

    # emulate QTextCursor APIs used in main.py
    def hasSelection(self):
        return self._has_selection

    def select(self, mode):
        # For LineUnderCursor we select the first line
        text = self.editor.text
        if "\u2029" in text:
            sep = "\u2029"
        else:
            sep = "\n"
        first_line, _, rest = text.partition(sep)
        self._selected_text = first_line
        self._selected_range = (0, len(first_line))
        self._has_selection = True

    def selectedText(self):
        return self._selected_text

    # minimal insertText behaviour:
    # - if there is a selected text, replace the first occurrence of selected_text in editor.text
    # - otherwise append
    def insertText(self, txt):
        if self._has_selection and self._selected_text is not None:
            old = self.editor.text
            # replace first occurrence of selected_text only
            new = old.replace(self._selected_text, txt, 1)
            self.editor.text = new
            # reset selection state
            self._selected_text = ""
            self._has_selection = False
            self._selected_range = None
        else:
            # append
            self.editor.text = self.editor.text + txt

    # simple helpers for selection start/end used nowhere in our tested branch
    def selectionStart(self):
        return 0

    def selectionEnd(self):
        return len(self.editor.text)

    def setPosition(self, pos):
        pass

    def movePosition(self, *args, **kwargs):
        pass

class FakeEditor:
    def __init__(self, initial_text=""):
        self.text = initial_text
        self._cursor = FakeCursor(self)

    def textCursor(self):
        return self._cursor

    def setTextCursor(self, cursor):
        # accept the cursor (no-op)
        self._cursor = cursor

    def document(self):
        # for QTextCursor(editor.document())
        return self

# Minimal fake shortcut manager used by intialize_shortcuts tests
class FakeShortcutManager:
    def __init__(self):
        self.added = []
        self.show_config_dialog_was_called = False

    def add_shortcut(self, name, seq, callback):
        self.added.append((name, seq, callback))

    def show_config_dialog(self):
        self.show_config_dialog_was_called = True

# Fake UI that lazily creates actions and provides required attributes
class FakeUI:
    def __init__(self):
        self.plainTextEdit = types.SimpleNamespace(text_edit=FakeEditor(""))
        self._actions = {}
        # provide placeholder methods used when connecting file actions
        self.handle_new_file = lambda *a, **k: None
        self.handle_open_file = lambda *a, **k: None
        self.handle_save_file = lambda *a, **k: None
        self.handle_save_file_as = lambda *a, **k: None
        self.handle_open_folder = lambda *a, **k: None
        self.toggle_sidebar = lambda *a, **k: None
        self.run_code = lambda *a, **k: None
        self.show_find_dialog = lambda *a, **k: None
        self.show_replace_dialog = lambda *a, **k: None
        # provide buttons list (intialize_shortcuts uses buttons[0] and buttons[19] in other functions)
        # we only need index 0 for the tests here
        self.buttons = [FakeButton()] + [FakeButton() for _ in range(20)]

    def __getattr__(self, name):
        # create action attributes dynamically if they start with 'action'
        if name.startswith("action"):
            if name not in self._actions:
                self._actions[name] = FakeAction()
            return self._actions[name]
        raise AttributeError(name)

# --- Fixtures to patch module-level Qt-related stuff and algorithms ---

@pytest.fixture(autouse=True)
def patch_main_globals(monkeypatch):
    # Provide minimal ALGORITHMS covering all keys referenced in connect_to_action
    fake_alg = {
        "Sorting": {
            "Bubble Sort": "BUBBLE_CODE",
            "Insertion Sort": "INSERT_CODE",
            "Quick Sort": "QUICK_CODE",
            "Merge Sort": "MERGE_CODE",
        },
        "Searching": {
            "Binary Search": "BINARY_CODE",
            "Linear Search": "LINEAR_CODE",
        },
        "Data Structures": {
            "Linked List": "LL_CODE",
            "Stack": "STACK_CODE",
            "Queue": "QUEUE_CODE",
        },
        "Graph Algorithms": {
            "BFS": "BFS_CODE",
            "DFS": "DFS_CODE",
        },
        "Dynamic Programming": {
            "Fibonacci": "FIB_CODE",
            "Knapsack": "KNAP_CODE",
        },
        "Shortest Path": {
            "Dijkstra": "DIJ_CODE",
            "Bellman-Ford": "BF_CODE",
            "Floyd-Warshall": "FW_CODE",
        },
        "Other": {
            "Prime Check": "PRIME_CODE",
            "GCD": "GCD_CODE",
        },
    }
    monkeypatch.setattr(main, "ALGORITHMS", fake_alg)

    # Provide a simple QtGui.QTextCursor container so main.comment_line_or_selection doesn't error
    fake_qtextcursor_consts = types.SimpleNamespace(
        LineUnderCursor=1,
        StartOfBlock=2,
        EndOfBlock=3,
        KeepAnchor=4
    )
    fake_qtgui = types.SimpleNamespace(QTextCursor=fake_qtextcursor_consts)
    monkeypatch.setattr(main, "QtGui", fake_qtgui, raising=False)

    # Replace main.QTextCursor with our FakeCursor class so any calls to QTextCursor(...) won't require PyQt
    monkeypatch.setattr(main, "QTextCursor", FakeCursor, raising=False)

    yield
    # no special teardown required

# --- Tests ---

def test_insert_algorithm_appends_text():
    ui = FakeUI()
    editor = ui.plainTextEdit.text_edit
    assert editor.text == ""
    insert_algorithm(ui, "MY_ALGO();")
    assert "MY_ALGO();" in editor.text

def test_get_current_editor_returns_widget():
    class TabWidget:
        def __init__(self, widget):
            self._w = widget
        def currentWidget(self):
            return self._w
    sentinel = object()
    tab = TabWidget(sentinel)
    assert get_current_editor(tab) is sentinel

def test_connect_to_action_inserts_algorithm_when_action_fired():
    ui = FakeUI()
    # ensure the editor starts empty
    editor = ui.plainTextEdit.text_edit
    assert editor.text == ""

    # connect actions
    connect_to_action(ui)

    # simulate triggering the Bubble Sort action
    ui.actionBubbleSort.triggered.fire()

    # after firing, algorithm from ALGORITHMS should be inserted
    assert "BUBBLE_CODE" in editor.text

def test_intialize_shortcuts_registers_shortcuts_and_button_connects(monkeypatch):
    ui = FakeUI()
    fake_mgr = FakeShortcutManager()
    # assign into module as expected by intialize_shortcuts
    monkeypatch.setattr(main, "shortcut_manager", fake_mgr, raising=False)

    # call initializer
    intialize_shortcuts(ui)

    # check some expected shortcuts were registered
    names = [n for (n, _, _) in fake_mgr.added]
    assert "New File" in names
    assert "Save File" in names
    assert "Toggle Explorer" in names
    assert "Comment line" in names

    # clicking the first button should call show_config_dialog on the manager
    assert not fake_mgr.show_config_dialog_was_called
    ui.buttons[0].clicked.fire()
    assert fake_mgr.show_config_dialog_was_called

def test_comment_line_or_selection_toggles_comment_on_line():
    ui = FakeUI()
    # put two lines into editor
    ui.plainTextEdit.text_edit = FakeEditor("line1\nline2")
    # ensure cursor has no selection initially
    cursor = ui.plainTextEdit.text_edit.textCursor()
    cursor._has_selection = False

    # first call should add '//' to first line
    comment_line_or_selection(ui)
    assert ui.plainTextEdit.text_edit.text.startswith("//line1")

    # second call should remove the '//'
    comment_line_or_selection(ui)
    assert ui.plainTextEdit.text_edit.text.startswith("line1")