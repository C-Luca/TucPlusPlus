"""
Main entry point for the TuC++ IDE.

This module initializes the application, sets up the UI,
and connects all components together.
"""

import sys
import os

from PyQt5 import QtWidgets

# Main window class
from window import Ui_MainWindow

# Utilities and helpers
from Utils.Constants.algorithms import ALGORITHMS
from App.Helpers.ShortcutConfig import ShortcutManager
from App.Helpers.GitIntegration import GitManager
from App.Helpers.CommentHandler import comment_line_or_selection
from Utils.Styles.Utils import (
    MAIN_WINDOW_STYLE, PLACEHOLDER_STYLE, BUTTON_STYLE,
    TERMINAL_STYLE, EDITOR_FONT_SIZE, EDITOR_STYLE
)


def insert_algorithm(ui, algorithm_code):
    """
    Insert algorithm code at the current cursor position in the editor.
    
    Args:
        ui: The main UI instance
        algorithm_code: The code snippet to insert
    """
    editor = ui.plainTextEdit.text_edit
    cursor = editor.textCursor()
    cursor.insertText(algorithm_code)
    editor.setTextCursor(cursor)

def connect_to_action(ui):
        # Connect algorithm actions to their respective functions
    # Sorting algorithms
    ui.actionBubbleSort.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Sorting"]["Bubble Sort"]))
    ui.actionInsertionSort.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Sorting"]["Insertion Sort"]))
    ui.actionQuickSort.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Sorting"]["Quick Sort"]))
    ui.actionMergeSort.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Sorting"]["Merge Sort"]))
    
    # Searching algorithms
    ui.actionBinarySearch.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Searching"]["Binary Search"]))
    ui.actionLinearSearch.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Searching"]["Linear Search"]))
    
    # Data structures
    ui.actionLinkedList.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Data Structures"]["Linked List"]))
    ui.actionStack.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Data Structures"]["Stack"]))
    ui.actionQueue.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Data Structures"]["Queue"]))
    
    # Graph algorithms
    ui.actionBFS.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Graph Algorithms"]["BFS"]))
    ui.actionDFS.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Graph Algorithms"]["DFS"]))
    
    # Dynamic programming
    ui.actionFibonacci.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Dynamic Programming"]["Fibonacci"]))
    ui.actionKnapsack.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Dynamic Programming"]["Knapsack"]))
    
    #Shortest path algorithms
    ui.actionDijkstra.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Shortest Path"]["Dijkstra"]))
    ui.actionBellmanFord.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Shortest Path"]["Bellman-Ford"]))
    ui.actionFloydWarshall.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Shortest Path"]["Floyd-Warshall"]))

    # Other algorithms
    ui.actionPrimeCheck.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Other"]["Prime Check"]))
    ui.actionGCD.triggered.connect(
        lambda: insert_algorithm(ui, ALGORITHMS["Other"]["GCD"]))
    

    # Connect Files actions to their respective functions
    #Si aici si in shortcuts apelam acum handler functions din window.py - care manevreaza sistemul de filebar si apeleaza functiile din file_methods.py
    #ik codul e un mess trebuie sa ii mai dam refactor ca at this rate ajungem cu 70% din proiect in window.py
    ui.actionNewFile.triggered.connect(
        ui.handle_new_file
    )
    ui.actionOpenFile.triggered.connect(
        ui.handle_open_file
    )
    ui.actionSaveFile.triggered.connect(
        ui.handle_save_file
    )
    ui.actionSaveFileAs.triggered.connect(
        ui.handle_save_file_as
    )
    ui.actionOpenFolder.triggered.connect(
        ui.handle_open_folder
    )

def intialize_shortcuts(ui):
    # Initialize the ShortcutManager - see the shortcuts.py file for more details :)
    # Add shortcuts with descriptive names and default key sequences
    shortcut_manager.add_shortcut("New File", "Ctrl+N", ui.handle_new_file)
    shortcut_manager.add_shortcut("Open File", "Ctrl+O", ui.handle_open_file)
    shortcut_manager.add_shortcut("Save File", "Ctrl+S", ui.handle_save_file)
    shortcut_manager.add_shortcut("Save File As", "Ctrl+Shift+S", ui.handle_save_file_as)
    shortcut_manager.add_shortcut("Open Folder", "Ctrl+K", ui.handle_open_folder)
    shortcut_manager.add_shortcut("Toggle Explorer", "Ctrl+B", ui.toggle_sidebar)
    shortcut_manager.add_shortcut("Run Code", "F5", lambda: getattr(ui, "code_runner", None) and ui.code_runner.run_code())
    shortcut_manager.add_shortcut("Comment line", "Ctrl+/", lambda: comment_line_or_selection(ui))
    shortcut_manager.add_shortcut("Find", "Ctrl+F", lambda: ui.show_find_dialog())
    shortcut_manager.add_shortcut("Replace", "Ctrl+H", lambda: ui.show_replace_dialog())
    shortcut_manager.add_shortcut("Zoom in", "Ctrl+=", ui.zoomIn)
    shortcut_manager.add_shortcut("Zoom out", "Ctrl+-",ui.zoomOut)
    
    
    # Prefer menu-based shortcut configuration (toolbar was removed in the redesign).
    if hasattr(ui, "actionConfigureShortcuts"):
        ui.actionConfigureShortcuts.triggered.connect(shortcut_manager.show_config_dialog)
    
def apply_style( ui, MainWindow):
    # app = QtWidgets.QApplication.instance()
    # app.setStyleSheet(style.GLOBAL_STYLE)  # Eliminat, nu mai există această variabilă
    MainWindow.setStyleSheet(MAIN_WINDOW_STYLE)
    # pe aici am aplicat styling-ul ala mizerabil
    ui.tree_view.setStyleSheet(PLACEHOLDER_STYLE)
    ui.terminal.setStyleSheet(PLACEHOLDER_STYLE)

    # Legacy toolbar buttons may not exist after UI redesign.
    if hasattr(ui, "buttons"):
        for button in ui.buttons:
            button.setStyleSheet(BUTTON_STYLE)

    editor = ui.plainTextEdit.text_edit

    editor.setStyleSheet(EDITOR_STYLE)
    # editor.setStyleSheet()
    font = editor.font()
    font.setPointSize(EDITOR_FONT_SIZE)
    editor.setFont(font)    

    ui.terminal.setStyleSheet(TERMINAL_STYLE)

if __name__ == "__main__":
    # Initialize the application
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)
    
    # Create Git manager bound to the project root
    project_root = os.path.dirname(os.path.abspath(__file__))
    ui.git_manager = GitManager(ui=ui, repo_path=project_root)

    # Show the window
    MainWindow.showMaximized()
    MainWindow.show()

    # Apply styles
    editor = ui.plainTextEdit.text_edit
    apply_style(ui, MainWindow)
    
    # Initialize shortcuts
    shortcut_manager = ShortcutManager(MainWindow)
    ui.shortcut_manager = shortcut_manager
    intialize_shortcuts(ui)

    # Connect algorithm actions
    connect_to_action(ui)

    # Initialize theme manager
    from Highlighter.theme import ThemeManager
    theme_manager = ThemeManager(ui.plainTextEdit.highlighter)

    # Show editor and start the event loop
    editor.show()
    
    # Run the application - note: code after this won't execute
    exit_code = app.exec_()
    
    # Cleanup (will only run if app exits normally)
    try:
        if hasattr(ui, 'plainTextEdit') and hasattr(ui.plainTextEdit, 'Lsp'):
            ui.plainTextEdit.Lsp.shutdown()
    except (AttributeError, RuntimeError) as e:
        # AttributeError: LSP object or method doesn't exist
        # RuntimeError: LSP process already terminated or other runtime issues
        import logging
        logging.warning("Error shutting down LSP for ui.plainTextEdit: %s", e)
    except Exception as e:
        # Unexpected exception - log with full details
        import logging
        logging.exception("Unexpected error shutting down LSP for ui.plainTextEdit: %s", e)
    
    sys.exit(exit_code)
