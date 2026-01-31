import glob
import logging
import os
import sys
from pathlib import Path

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QSplitter, QDialog, QVBoxLayout, QLabel, QLineEdit, QHBoxLayout, QPushButton, QSizePolicy, QFileDialog, QMessageBox, QStackedWidget
from App.Helpers.CodeRunner import Code_Runner
from App.Widgets.SettingsDialog import SettingsDialog
from App.Widgets.CustomTitleBar import CustomTitleBar

from App.Helpers.FileSystem.folder_open import initialize_sidebar_and_splitter, open_folder
import App.Helpers.FileSystem.FileTab as FileTab, App.Widgets.editor as editor
import App.Helpers.FileSystem.file_methods as fm
from App.Helpers.GitIntegration import GitManager
from App.Widgets.FindReplaceDialog import FindDialog
from App.Widgets.FindReplaceDialog import ReplaceDialog

from App.Widgets.TerminalWidget import TerminalWidget
from App.Widgets.StatusBar import StatusBar
from Highlighter.theme import HighlighterThemeFactory
from App.Widgets.WelcomeWidget import WelcomeWidget
from App.Widgets.CommandPalette import CommandPaletteDialog
from App.UI.ButtonBuilder import ButtonBuilder
from App.Widgets.Dialogs.CustomInputDialog import CustomInputDialog

# Import centralized styles
from App.Styles.window_styles import (
    MENU_BUTTON_STYLE, MENU_STYLE, NUMBER_BAR_BUTTON_STYLE,
    TOOLBAR_BUTTON_STYLE, TOOLBAR_PRIMARY_BUTTON_STYLE,
    TAB_WIDGET_STYLE, TREE_VIEW_STYLE, SIDEBAR_HEADER_STYLE,
    SIDEBAR_ICON_BAR_STYLE, EXPLORER_SEARCH_STYLE,
    MOVE_BUTTON_STYLE, CLOSE_BUTTON_STYLE,
    ROOT_FOLDER_LABEL_STYLE, EXPLORER_TITLE_STYLE,
    SIDEBAR_CONTAINER_STYLE, SPLITTER_STYLE,
    MENU_BAR_STYLE
)
from App.Styles.colors import Colors


def _get_svg_dir():
    """Get the SVG directory path, handling both normal and frozen (PyInstaller) environments."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # Running in a PyInstaller bundle
        return Path(sys._MEIPASS) / "SVGs"
    else:
        # Running in normal Python environment
        return Path(__file__).resolve().parent / "SVGs"


# def make_icon(name: str) -> QIcon:
#     """Create a QIcon from an SVG file name using resolved absolute path."""
#     svg_path = _get_svg_dir() / name
#     return QIcon(str(svg_path))
def make_icon(name: str) -> QIcon:
    svg_path = _get_svg_dir() / name
    return QIcon(str(svg_path))


def _get_base_path() -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent

def _get_svg_dir() -> Path:
    return _get_base_path() / "SVGs"




class Ui_MainWindow(QtCore.QObject):
    # Named button indices to avoid hardcoded magic numbers
    class ButtonIndex:
        PLACEHOLDER_1 = 0
        SETTINGS = 1
        NEW_FILE = 2
        OPEN_FILE = 3
        OPEN_FOLDER = 4
        SAVE_FILE = 5
        UNDO = 6
        REDO = 7
        CUT = 8
        COPY = 9
        PASTE = 10
        SELECT_ALL = 11
        AI_CHATBOT = 12
        OPEN_TERMINAL = 13
        RUN_CODE = 14
        STOP_RUNNING = 15
        COMMENT = 16
        MULTILINE_COMMENT = 17
        FORMAT = 18
        FIND = 19
        REPLACE = 20
        ZOOM_IN = 21
        ZOOM_OUT = 22

    # Style references from centralized module
    menu_button_style = MENU_BUTTON_STYLE
    menu_style = MENU_STYLE
    number_bar_button_style = NUMBER_BAR_BUTTON_STYLE
    toolbar_button_style = TOOLBAR_BUTTON_STYLE
    toolbar_primary_button_style = TOOLBAR_PRIMARY_BUTTON_STYLE

    def _calculate_main_splitter_sizes(self, total_width=None):
        """Calculate main splitter sizes (sidebar/editor) based on available width."""
        if total_width is None:
            total_width = getattr(self, 'centralwidget', None)
            total_width = total_width.width() if total_width else 1200
        if total_width <= 0:
            total_width = 1200  # fallback
        # Sidebar: 22% of width, min 220px, max 380px
        sidebar_width = max(220, min(380, int(total_width * 0.22)))
        editor_width = total_width - sidebar_width
        return [sidebar_width, editor_width]

    def _calculate_terminal_splitter_sizes(self, total_height=None):
        """Calculate terminal splitter sizes (content/terminal) based on available height."""
        if total_height is None:
            total_height = getattr(self, 'centralwidget', None)
            total_height = total_height.height() if total_height else 800
        if total_height <= 0:
            total_height = 800  # fallback
        # Terminal: 15% of height, min 80px, max 200px
        terminal_height = max(80, min(200, int(total_height * 0.15)))
        content_height = total_height - terminal_height
        return [content_height, terminal_height]

    def setup_menu_bar(self, MainWindow):
        # Beginner mode toggle (default ON)
        self.actionBeginnerMode = QtWidgets.QAction("Beginner mode", MainWindow)
        self.actionBeginnerMode.setCheckable(True)
        try:
            settings = QtCore.QSettings("Tuc", "CppIDE")
            is_beginner = settings.value("ui_beginner_mode", True, type=bool)
        except Exception:
            is_beginner = True
        self.actionBeginnerMode.setChecked(bool(is_beginner))

        # Compact standard menu bar (beginner-friendly).
        self.menu_bar = QtWidgets.QMenuBar()
        self.menu_bar.setNativeMenuBar(False)
        self.menu_bar.setFixedHeight(26)
        self.menu_bar.setStyleSheet(MENU_BAR_STYLE)

        # Reuse existing File menu/actions created by add_algorithms_menu()
        self.fileMenu.setTitle("File")
        self.fileMenu.setStyleSheet(self.menu_style)

        self.menuEdit = QtWidgets.QMenu("Edit")
        self.menuEdit.setStyleSheet(self.menu_style)
        self.menuView = QtWidgets.QMenu("View")
        self.menuView.setStyleSheet(self.menu_style)
        self.menuNavigate = QtWidgets.QMenu("Navigate")
        self.menuNavigate.setStyleSheet(self.menu_style)
        self.menuCode = QtWidgets.QMenu("Code")
        self.menuCode.setStyleSheet(self.menu_style)
        self.menuTools = QtWidgets.QMenu("Tools")
        self.menuTools.setStyleSheet(self.menu_style)
        self.menuRun = QtWidgets.QMenu("Run")
        self.menuRun.setStyleSheet(self.menu_style)
        self.menuHelp = QtWidgets.QMenu("Help")
        self.menuHelp.setStyleSheet(self.menu_style)

        # Actions that used to live on the old toolbar/section buttons
        self.actionUndo = QtWidgets.QAction("Undo", MainWindow)
        self.actionRedo = QtWidgets.QAction("Redo", MainWindow)
        self.actionCut = QtWidgets.QAction("Cut", MainWindow)
        self.actionCopy = QtWidgets.QAction("Copy", MainWindow)
        self.actionPaste = QtWidgets.QAction("Paste", MainWindow)
        self.actionSelectAll = QtWidgets.QAction("Select All", MainWindow)
        self.actionFind = QtWidgets.QAction("Find", MainWindow)
        self.actionReplace = QtWidgets.QAction("Replace", MainWindow)
        self.actionZoomIn = QtWidgets.QAction("Zoom In", MainWindow)
        self.actionZoomOut = QtWidgets.QAction("Zoom Out", MainWindow)
        self.actionToggleTerminal = QtWidgets.QAction("Toggle Terminal", MainWindow)
        self.actionShowBuildOutputs = QtWidgets.QAction("Show build outputs", MainWindow)
        self.actionShowBuildOutputs.setCheckable(True)
        self.actionShowBuildOutputs.setChecked(False)
        self.actionAssistant = QtWidgets.QAction("Assistant", MainWindow)
        self.actionFormat = QtWidgets.QAction("Format File", MainWindow)
        self.actionRun = QtWidgets.QAction("Run", MainWindow)
        self.actionStop = QtWidgets.QAction("Stop", MainWindow)
        self.actionSettings = QtWidgets.QAction("Settings", MainWindow)
        self.actionConfigureShortcuts = QtWidgets.QAction("Configure Shortcuts", MainWindow)
        self.actionAbout = QtWidgets.QAction("About", MainWindow)
        # Git actions
        self.actionGitPull = QtWidgets.QAction("Pull", MainWindow)
        self.actionGitPush = QtWidgets.QAction("Push", MainWindow)
        self.actionGitStatus = QtWidgets.QAction("Status", MainWindow)
        self.actionGitCommitPush = QtWidgets.QAction("Commit && Push", MainWindow)
        self.actionGitBranches = QtWidgets.QAction("Branches...", MainWindow)

        # Wire actions to existing behavior (avoid breaking functionality).
        self.actionUndo.triggered.connect(lambda: editor.Utility_Functions.undo(self.plainTextEdit))
        self.actionRedo.triggered.connect(lambda: editor.Utility_Functions.redo(self.plainTextEdit))
        self.actionCut.triggered.connect(lambda: editor.Utility_Functions.cut(self.plainTextEdit))
        self.actionCopy.triggered.connect(lambda: editor.Utility_Functions.copy(self.plainTextEdit))
        self.actionPaste.triggered.connect(lambda: editor.Utility_Functions.paste(self.plainTextEdit))
        self.actionSelectAll.triggered.connect(lambda: editor.Utility_Functions.select_all(self.plainTextEdit))
        self.actionFind.triggered.connect(self.show_find_dialog)
        self.actionReplace.triggered.connect(self.show_replace_dialog)
        self.actionZoomIn.triggered.connect(self.zoomIn)
        self.actionZoomOut.triggered.connect(self.zoomOut)
        self.actionToggleTerminal.triggered.connect(self.toggle_tab_widget)
        self.actionShowBuildOutputs.toggled.connect(self._on_show_build_outputs_toggled)
        self.actionAssistant.triggered.connect(
            lambda: self.plainTextEdit.open_right_panel("Assistant")
            if hasattr(self, "plainTextEdit") and hasattr(self.plainTextEdit, "open_right_panel")
            else self.toggle_ai_chatbot_tab()
        )
        self.actionFormat.triggered.connect(lambda: self.plainTextEdit.format_code())
        self.actionRun.triggered.connect(lambda: self.code_runner.run_code())
        self.actionStop.triggered.connect(lambda: Code_Runner.abort_run(self.code_runner))
        self.actionSettings.triggered.connect(lambda: self.show_settings_dialog(MainWindow=self.centralwidget.window()))
        # shortcut_manager is created in main.py; if present, route to it
        self.actionConfigureShortcuts.triggered.connect(
            lambda: self.shortcut_manager.show_config_dialog() if hasattr(self, 'shortcut_manager') else None
        )
        self.actionAbout.triggered.connect(self.show_about_dialog)
        # Git action connections (git_manager is created later, so use lambdas with hasattr check)
        self.actionGitPull.triggered.connect(lambda: self.git_manager.pull() if hasattr(self, 'git_manager') else None)
        self.actionGitPush.triggered.connect(lambda: self.git_manager.push() if hasattr(self, 'git_manager') else None)
        self.actionGitStatus.triggered.connect(lambda: self.git_manager.status() if hasattr(self, 'git_manager') else None)
        self.actionGitCommitPush.triggered.connect(lambda: self.git_manager.commit_and_push() if hasattr(self, 'git_manager') else None)
        self.actionGitBranches.triggered.connect(lambda: self.git_manager.show_branch_selector() if hasattr(self, 'git_manager') else None)
        self.actionBeginnerMode.toggled.connect(self.set_beginner_mode)

        # Build menus
        self.menuEdit.addActions([self.actionUndo, self.actionRedo])
        self.menuEdit.addSeparator()
        self.menuEdit.addActions([self.actionCut, self.actionCopy, self.actionPaste, self.actionSelectAll])

        self.menuView.addAction(self.actionToggleTerminal)
        self.menuView.addAction(self.actionShowBuildOutputs)
        self.menuView.addSeparator()
        self.menuView.addAction(self.actionBeginnerMode)
        self.menuView.addSeparator()
        self.menuView.addActions([self.actionZoomIn, self.actionZoomOut])

        self.menuNavigate.addActions([self.actionFind, self.actionReplace])

        # Code: algorithms submenu (templates)
        self.algorithmsMenu.setTitle("Insert Template")
        self.algorithmsMenu.setStyleSheet(self.menu_style)
        self.menuCode.addMenu(self.algorithmsMenu)
        self.menuCode.addSeparator()
        self.menuCode.addAction(self.actionFormat)

        self.menuTools.addActions([self.actionSettings, self.actionConfigureShortcuts])
        self.menuTools.addSeparator()
        # Git submenu
        self.menuGit = QtWidgets.QMenu("Git", self.menuTools)
        self.menuGit.setStyleSheet(self.menu_style)
        self.menuGit.addAction(self.actionGitPull)
        self.menuGit.addAction(self.actionGitPush)
        self.menuGit.addAction(self.actionGitStatus)
        self.menuGit.addAction(self.actionGitCommitPush)
        self.menuGit.addSeparator()
        self.menuGit.addAction(self.actionGitBranches)
        self.menuTools.addMenu(self.menuGit)

        self.menuRun.addAction(self.actionRun)
        self.menuRun.addAction(self.actionStop)

        self.menuHelp.addAction(self.actionAbout)

        # Attach to menu bar
        self.menu_bar.addMenu(self.fileMenu)
        self.menu_bar.addMenu(self.menuEdit)
        self.menu_bar.addMenu(self.menuView)
        self.menu_bar.addMenu(self.menuNavigate)
        self.menu_bar.addMenu(self.menuCode)
        self.menu_bar.addMenu(self.menuTools)
        self.menu_bar.addMenu(self.menuRun)
        self.menu_bar.addMenu(self.menuHelp)

    def setup_main_toolbar(self):
        # Single, prioritized toolbar row (beginner-first).
        self.toolbar_bar = QtWidgets.QWidget()
        self.toolbar_bar.setObjectName("main_toolbar")
        self.toolbar_bar.setFixedHeight(48)
        self.toolbar_bar.setStyleSheet("background: #23272b; border-bottom: 1px solid #1e222a;")

        layout = QtWidgets.QHBoxLayout(self.toolbar_bar)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(8)

        self.btn_new = QtWidgets.QPushButton("New")
        self.btn_open_folder = QtWidgets.QPushButton("Open Folder")
        self.btn_save = QtWidgets.QPushButton("Save")

        # Run is the primary action.
        self.run_button = QtWidgets.QPushButton("Run")
        self.stop_button = QtWidgets.QPushButton("Stop")
        self.stop_button.setEnabled(False)

        self.btn_format = QtWidgets.QPushButton("Format")
        self.btn_assistant = QtWidgets.QPushButton("Assistant")

        # Icons + labels (beginner-friendly). Use standard Qt icons to avoid missing asset paths.
        try:
            st = QtWidgets.QApplication.style()
            self.btn_new.setIcon(st.standardIcon(QtWidgets.QStyle.SP_FileIcon))
            self.btn_open_folder.setIcon(st.standardIcon(QtWidgets.QStyle.SP_DirOpenIcon))
            self.btn_save.setIcon(st.standardIcon(QtWidgets.QStyle.SP_DialogSaveButton))
            self.run_button.setIcon(st.standardIcon(QtWidgets.QStyle.SP_MediaPlay))
            self.stop_button.setIcon(st.standardIcon(QtWidgets.QStyle.SP_MediaStop))
            self.btn_format.setIcon(st.standardIcon(QtWidgets.QStyle.SP_BrowserReload))
            self.btn_assistant.setIcon(st.standardIcon(QtWidgets.QStyle.SP_MessageBoxInformation))
        except Exception as e:
            logging.debug("Could not set toolbar icons: %s", e)

        for b in (self.btn_new, self.btn_open_folder, self.btn_save, self.stop_button, self.btn_format, self.btn_assistant):
            b.setStyleSheet(self.toolbar_button_style)
            b.setCursor(Qt.PointingHandCursor)
        self.run_button.setStyleSheet(self.toolbar_primary_button_style)
        self.run_button.setCursor(Qt.PointingHandCursor)

        self.run_status_label = QtWidgets.QLabel("Ready")
        self.run_status_label.setStyleSheet("color: #a9b4c0; padding-left: 4px; padding-right: 4px;")

        layout.addWidget(self.btn_new)
        layout.addWidget(self.btn_open_folder)
        layout.addWidget(self.btn_save)
        layout.addSpacing(8)
        layout.addWidget(self.run_button)
        layout.addWidget(self.stop_button)
        layout.addWidget(self.run_status_label)
        layout.addStretch()
        layout.addWidget(self.btn_format)
        layout.addWidget(self.btn_assistant)

        # Wire to existing handlers
        self.btn_new.clicked.connect(self.handle_new_file)
        self.btn_open_folder.clicked.connect(self.handle_open_folder)
        self.btn_save.clicked.connect(self.handle_save_file)
        self.btn_format.clicked.connect(lambda: self.plainTextEdit.format_code())
        self.btn_assistant.clicked.connect(
            lambda: self.plainTextEdit.open_right_panel("Assistant")
            if hasattr(self, "plainTextEdit") and hasattr(self.plainTextEdit, "open_right_panel")
            else self.toggle_ai_chatbot_tab()
        )

        # Run/Stop wired after CodeRunner exists (but buttons exist for CodeRunner to attach too).
        # We'll still connect here for robustness.
        # Run/Stop wiring is owned by CodeRunner to avoid double-invocation bugs.

    def _on_show_build_outputs_toggled(self, checked: bool):
        """Handle Show build outputs toggle action."""
        try:
            tree_view = getattr(self, "tree_view", None)
            if tree_view is None:
                return
            proxy_model = getattr(tree_view, "_proxy_model", None)
            if proxy_model is None:
                return
            proxy_model.set_show_build_outputs(bool(checked))
        except Exception as e:
            logging.exception("Failed to toggle build outputs visibility: %s", e)

    def set_beginner_mode(self, enabled: bool):
        """Beginner mode: reduce clutter and show stronger hints."""
        try:
            settings = QtCore.QSettings("Tuc", "CppIDE")
            settings.setValue("ui_beginner_mode", bool(enabled))
        except Exception as e:
            logging.exception("Failed to save beginner mode setting: %s", e)

        # In beginner mode, keep bottom Assistant Chat hidden (Assistant lives in right panel).
        try:
            for i in range(self.tab_widget.count()):
                if self.tab_widget.tabText(i) == "Assistant Chat":
                    self.tab_widget.setTabVisible(i, not enabled)
                    break
        except Exception as e:
            logging.exception("Failed to toggle Assistant Chat tab visibility: %s", e)

    def show_command_palette(self):
        try:
            self.command_palette.open_and_focus()
        except Exception as e:
            logging.exception("Failed to open command palette: %s", e)

    def show_editor_view(self):
        try:
            self.document_stack.setCurrentWidget(self.plainTextEdit)
        except Exception as e:
            logging.exception("Failed to show editor view: %s", e)

    def show_welcome_view(self):
        try:
            if hasattr(self, "welcome_widget"):
                self.document_stack.setCurrentWidget(self.welcome_widget)
        except Exception as e:
            logging.exception("Failed to show welcome view: %s", e)

    def add_sections(self):
        # Dedicated widget to keep the top command bar height stable
        self.section_bar = QtWidgets.QWidget()
        self.section_bar.setObjectName("section_bar")
        self.section_bar.setFixedHeight(72)
        self.sectionLayout = QtWidgets.QHBoxLayout(self.section_bar)
        self.sectionLayout.setContentsMargins(24, 0, 24, 0)
        self.sectionLayout.setSpacing(15)
        self.sections = []

        # Section names
        self.section_names = [
            "Logo", "File", "Edit", "View", "Navigate",
            "Code", "Tools", "Run", "Window", "Help"
        ]

        for name in self.section_names:
            button = QtWidgets.QPushButton(name)
            button.setObjectName(name)
            button.setStyleSheet(self.menu_button_style)
            button.setCursor(Qt.PointingHandCursor)
            button.setFocusPolicy(Qt.NoFocus)  # Prevent focus retention to keep hover working
            button.setFixedHeight(48)
            self.sections.append(button)
            self.sectionLayout.addWidget(button)

    def add_algorithms_menu(self, MainWindow):
        self.fileMenu = QtWidgets.QMenu()
        self.actionNewFile = QtWidgets.QAction(MainWindow)
        self.actionNewFile.setObjectName("actionNewFile")
        self.actionOpenFile = QtWidgets.QAction(MainWindow)
        self.actionOpenFile.setObjectName("actionOpenFile")
        self.actionSaveFile = QtWidgets.QAction(MainWindow)
        self.actionSaveFile.setObjectName("actionSaveFile")
        self.actionSaveFileAs = QtWidgets.QAction(MainWindow)
        self.actionSaveFileAs.setObjectName("actionSaveFileAs")
        self.actionOpenFolder = QtWidgets.QAction(MainWindow)
        self.actionOpenFolder.setObjectName("actionOpenFolder")

        self.fileMenu.addAction(self.actionNewFile)
        self.fileMenu.addAction(self.actionOpenFile)
        self.fileMenu.addAction(self.actionSaveFile)
        self.fileMenu.addAction(self.actionSaveFileAs)
        self.fileMenu.addAction(self.actionOpenFolder)

        #Alg de Sortare
        self.algorithmsMenu = QtWidgets.QMenu()
        self.menuSorting = QtWidgets.QMenu("Sorting", self.algorithmsMenu)
        self.actionBubbleSort = QtWidgets.QAction(MainWindow)
        self.actionBubbleSort.setObjectName("actionBubbleSort")
        self.actionInsertionSort = QtWidgets.QAction(MainWindow)
        self.actionInsertionSort.setObjectName("actionInsertionSort")
        self.actionQuickSort = QtWidgets.QAction(MainWindow)
        self.actionQuickSort.setObjectName("actionQuickSort")
        self.actionMergeSort = QtWidgets.QAction(MainWindow)
        self.actionMergeSort.setObjectName("actionMergeSort")
        self.menuSorting.addAction(self.actionBubbleSort)
        self.menuSorting.addAction(self.actionInsertionSort)
        self.menuSorting.addAction(self.actionQuickSort)
        self.menuSorting.addAction(self.actionMergeSort)

        #Alg de Cautare
        self.menuSearching = QtWidgets.QMenu("Searching", self.algorithmsMenu)
        self.actionBinarySearch = QtWidgets.QAction(MainWindow)
        self.actionBinarySearch.setObjectName("actionBinarySearch")
        self.actionLinearSearch = QtWidgets.QAction(MainWindow)
        self.actionLinearSearch.setObjectName("actionLinearSearch")
        self.menuSearching.addAction(self.actionBinarySearch)
        self.menuSearching.addAction(self.actionLinearSearch)

        #Structuri de Date
        self.menuDataStructures = QtWidgets.QMenu("Data Structures", self.algorithmsMenu)
        self.actionLinkedList = QtWidgets.QAction(MainWindow)
        self.actionLinkedList.setObjectName("actionLinkedList")
        self.actionStack = QtWidgets.QAction(MainWindow)
        self.actionStack.setObjectName("actionStack")
        self.actionQueue = QtWidgets.QAction(MainWindow)
        self.actionQueue.setObjectName("actionQueue")
        self.menuDataStructures.addAction(self.actionLinkedList)
        self.menuDataStructures.addAction(self.actionStack)
        self.menuDataStructures.addAction(self.actionQueue)

        #Alg de Grafuri
        self.menuGraphAlgorithms = QtWidgets.QMenu("Graph Algorithms", self.algorithmsMenu)
        self.actionBFS = QtWidgets.QAction(MainWindow)
        self.actionBFS.setObjectName("actionBFS")
        self.actionDFS = QtWidgets.QAction(MainWindow)
        self.actionDFS.setObjectName("actionDFS")
        self.menuGraphAlgorithms.addAction(self.actionBFS)
        self.menuGraphAlgorithms.addAction(self.actionDFS)

        #Alg de Programare Dinamica
        self.menuDynamicProgramming = QtWidgets.QMenu("Dynamic Programming", self.algorithmsMenu)
        self.actionFibonacci = QtWidgets.QAction(MainWindow)
        self.actionFibonacci.setObjectName("actionFibonacci")
        self.actionKnapsack = QtWidgets.QAction(MainWindow)
        self.actionKnapsack.setObjectName("actionKnapsack")
        self.menuDynamicProgramming.addAction(self.actionFibonacci)
        self.menuDynamicProgramming.addAction(self.actionKnapsack)

        #Alg de tip Shortest Path
        self.menuShortestPath = QtWidgets.QMenu("Shortest Path", self.algorithmsMenu)
        self.actionDijkstra = QtWidgets.QAction(MainWindow)
        self.actionDijkstra.setObjectName("actionDijkstra")
        self.actionFloydWarshall = QtWidgets.QAction(MainWindow)
        self.actionFloydWarshall.setObjectName("actionFloydWarshall")
        self.actionBellmanFord = QtWidgets.QAction(MainWindow)
        self.actionBellmanFord.setObjectName("actionBellmanFord")
        self.menuShortestPath.addAction(self.actionDijkstra)
        self.menuShortestPath.addAction(self.actionFloydWarshall)
        self.menuShortestPath.addAction(self.actionBellmanFord)

        #Alg Diversi
        self.menuOther = QtWidgets.QMenu("Other", self.algorithmsMenu)
        self.actionPrimeCheck = QtWidgets.QAction(MainWindow)
        self.actionPrimeCheck.setObjectName("actionPrimeCheck")
        self.actionGCD = QtWidgets.QAction(MainWindow)
        self.actionGCD.setObjectName("actionGCD")
        self.menuOther.addAction(self.actionPrimeCheck)
        self.menuOther.addAction(self.actionGCD)

        # Add submenus to the Algorithms menu
        self.algorithmsMenu.addMenu(self.menuSorting)
        self.algorithmsMenu.addMenu(self.menuSearching)
        self.algorithmsMenu.addMenu(self.menuDataStructures)
        self.algorithmsMenu.addMenu(self.menuGraphAlgorithms)
        self.algorithmsMenu.addMenu(self.menuDynamicProgramming)
        self.algorithmsMenu.addMenu(self.menuShortestPath)
        self.algorithmsMenu.addMenu(self.menuOther)

        # Apply styles to menus and submenus
        self.fileMenu.setStyleSheet(self.menu_style)
        self.algorithmsMenu.setStyleSheet(self.menu_style)
        self.menuSorting.setStyleSheet(self.menu_style)
        self.menuSearching.setStyleSheet(self.menu_style)
        self.menuDataStructures.setStyleSheet(self.menu_style)
        self.menuGraphAlgorithms.setStyleSheet(self.menu_style)
        self.menuDynamicProgramming.setStyleSheet(self.menu_style)
        self.menuShortestPath.setStyleSheet(self.menu_style)
        self.menuOther.setStyleSheet(self.menu_style)
      
    def _setup_menu_button(self, button, menu):
        """
        Set up a button with hover-zone menu behavior.
        Each widget (button, menu, submenu) has its own tight hover box.
        Bridge zones connect parent menus to their submenus for smooth navigation.
        """
        # Store references and state on the button
        button._hover_menu = menu
        button._menu_visible = False
        button._submenu_map = {}  # Maps submenu -> parent menu
        
        # Timer for checking cursor position (fast interval for responsiveness)
        button._close_timer = QtCore.QTimer()
        button._close_timer.setSingleShot(True)
        button._close_timer.setInterval(30)  # Fast check interval for snappy response
        
        # Highlighted style for when menu is open
        highlighted_style = self.menu_button_style.replace(
            "QPushButton {",
            "QPushButton { background-color: " + Colors.ACCENT + "; color: " + Colors.PRIMARY + "; border: 2px solid " + Colors.PRIMARY + ";",
            1
        )
        
        def get_widget_box(widget, margin=8):
            """Get the global bounding box of a widget with margin."""
            rect = widget.rect()
            global_rect = QtCore.QRect(
                widget.mapToGlobal(rect.topLeft()),
                widget.mapToGlobal(rect.bottomRight())
            )
            return global_rect.adjusted(-margin, -margin, margin, margin)
        
        def get_bridge_zone(parent_menu, submenu):
            """
            Get the bridge zone between a parent menu and its submenu.
            This is the horizontal area connecting them for smooth navigation.
            """
            if not parent_menu.isVisible() or not submenu.isVisible():
                return None
            
            parent_rect = get_widget_box(parent_menu, margin=0)
            submenu_rect = get_widget_box(submenu, margin=0)
            
            # Determine if submenu is to the right or left of parent
            if submenu_rect.left() >= parent_rect.right() - 10:
                # Submenu is to the right
                bridge = QtCore.QRect(
                    parent_rect.right() - 5,
                    max(parent_rect.top(), submenu_rect.top()) - 10,
                    submenu_rect.left() - parent_rect.right() + 15,
                    min(parent_rect.bottom(), submenu_rect.bottom()) - max(parent_rect.top(), submenu_rect.top()) + 20
                )
            else:
                # Submenu is to the left
                bridge = QtCore.QRect(
                    submenu_rect.right() - 5,
                    max(parent_rect.top(), submenu_rect.top()) - 10,
                    parent_rect.left() - submenu_rect.right() + 15,
                    min(parent_rect.bottom(), submenu_rect.bottom()) - max(parent_rect.top(), submenu_rect.top()) + 20
                )
            
            return bridge
        
        def is_cursor_in_zone():
            """Check if cursor is within any widget's box or bridge zone."""
            cursor_pos = QtGui.QCursor.pos()
            
            # Check button (with slightly larger margin for the trigger area)
            btn_box = get_widget_box(button, margin=10)
            if btn_box.contains(cursor_pos):
                return True
            
            if not button._menu_visible:
                return False
            
            # Check main menu
            if menu.isVisible():
                menu_box = get_widget_box(menu, margin=8)
                if menu_box.contains(cursor_pos):
                    return True
                
                # Check bridge from button to menu
                btn_rect = get_widget_box(button, margin=0)
                menu_rect = get_widget_box(menu, margin=0)
                # Vertical bridge between button and menu
                bridge_btn_menu = QtCore.QRect(
                    min(btn_rect.left(), menu_rect.left()),
                    btn_rect.bottom() - 5,
                    max(btn_rect.width(), menu_rect.width()),
                    menu_rect.top() - btn_rect.bottom() + 15
                )
                if bridge_btn_menu.contains(cursor_pos):
                    return True
            
            # Check each submenu and its bridge to parent
            for submenu, parent in button._submenu_map.items():
                if submenu.isVisible():
                    submenu_box = get_widget_box(submenu, margin=8)
                    if submenu_box.contains(cursor_pos):
                        return True
                    
                    # Check bridge zone between parent and submenu
                    bridge = get_bridge_zone(parent, submenu)
                    if bridge and bridge.contains(cursor_pos):
                        return True
            
            return False
        
        def check_and_close():
            """Close menu if cursor is not in any hover zone."""
            if not is_cursor_in_zone():
                menu.hide()
                button._menu_visible = False
                button.setStyleSheet(self.menu_button_style)
            else:
                # Cursor is still in a zone, check again later
                button._close_timer.start()
        
        button._close_timer.timeout.connect(check_and_close)
        
        def show_menu():
            """Show the menu below the button."""
            # If menu is already visible, hide it (toggle behavior)
            if button._menu_visible:
                menu.hide()
                return
            
            pos = button.mapToGlobal(button.rect().bottomLeft())
            menu.popup(pos)
            button._menu_visible = True
            button.setStyleSheet(highlighted_style)
            # Start monitoring after a short delay to let menu fully appear
            QtCore.QTimer.singleShot(50, lambda: button._close_timer.start())
        
        def on_menu_hidden():
            """Handle menu being hidden (e.g., after action triggered)."""
            button._menu_visible = False
            button._close_timer.stop()
            button.setStyleSheet(self.menu_button_style)
        
        def on_hover_enter():
            """Called when cursor enters a tracked widget - stop close timer."""
            if button._menu_visible:
                button._close_timer.stop()
        
        def on_hover_leave():
            """Called when cursor leaves a tracked widget - check immediately."""
            if button._menu_visible:
                # Check immediately for snappy response
                QtCore.QTimer.singleShot(0, check_and_close)
        
        # Event filter to detect hover enter/leave
        class HoverEventFilter(QtCore.QObject):
            def __init__(self, parent, enter_cb, leave_cb):
                super().__init__(parent)
                self._enter_cb = enter_cb
                self._leave_cb = leave_cb
            
            def eventFilter(self, obj, event):
                if event.type() == QtCore.QEvent.Enter:
                    self._enter_cb()
                elif event.type() == QtCore.QEvent.Leave:
                    self._leave_cb()
                return False
        
        # Build submenu -> parent mapping recursively
        def map_submenus(parent_menu):
            """Map each submenu to its parent menu."""
            for action in parent_menu.actions():
                submenu = action.menu()
                if submenu is not None:
                    button._submenu_map[submenu] = parent_menu
                    map_submenus(submenu)
        
        map_submenus(menu)
        
        # Install event filter on button
        button._event_filter = HoverEventFilter(button, on_hover_enter, on_hover_leave)
        button.installEventFilter(button._event_filter)
        
        # Install event filter on main menu
        menu._event_filter = HoverEventFilter(menu, on_hover_enter, on_hover_leave)
        menu.installEventFilter(menu._event_filter)
        
        # Install event filter on all submenus
        for submenu in button._submenu_map.keys():
            submenu._event_filter = HoverEventFilter(submenu, on_hover_enter, on_hover_leave)
            submenu.installEventFilter(submenu._event_filter)
        
        # Connect menu hidden signal
        menu.aboutToHide.connect(on_menu_hidden)
        
        # Connect button click to show menu
        button.clicked.connect(show_menu)

    def connect_buttons(self):
        # Store menus as instance attributes so they persist
        for button in self.sections:
            if button.objectName() == "File":
                self.fileMenu.setStyleSheet(self.menu_style)
                self._setup_menu_button(button, self.fileMenu)
            elif button.objectName() == "Edit":
                edit_menu = QtWidgets.QMenu(self.centralwidget)
                edit_menu.addAction("Undo", lambda: editor.Utility_Functions.undo(self.plainTextEdit))
                edit_menu.addAction("Redo", lambda: editor.Utility_Functions.redo(self.plainTextEdit))
                edit_menu.addSeparator()
                edit_menu.addAction("Cut", lambda: editor.Utility_Functions.cut(self.plainTextEdit))
                edit_menu.addAction("Copy", lambda: editor.Utility_Functions.copy(self.plainTextEdit))
                edit_menu.addAction("Paste", lambda: editor.Utility_Functions.paste(self.plainTextEdit))
                edit_menu.addAction("Select All", lambda: editor.Utility_Functions.select_all(self.plainTextEdit))
                edit_menu.setStyleSheet(self.menu_style)
                self._edit_menu = edit_menu  # Keep reference
                self._setup_menu_button(button, edit_menu)
            elif button.objectName() == "View":
                view_menu = QtWidgets.QMenu(self.centralwidget)
                view_menu.addAction("Toggle Terminal", self.toggle_tab_widget)
                view_menu.addAction("Toggle Explorer", self.toggle_sidebar)
                # Add zoom actions if editor.Utility_Functions has them
                if hasattr(editor.Utility_Functions, 'zoom_in') and hasattr(editor.Utility_Functions, 'zoom_out'):
                    view_menu.addSeparator()
                    view_menu.addAction("Zoom In", lambda: editor.Utility_Functions.zoom_in(self.plainTextEdit))
                    view_menu.addAction("Zoom Out", lambda: editor.Utility_Functions.zoom_out(self.plainTextEdit))
                
                try:
                    parent_widget = getattr(self, 'centralwidget', None)
                    themes_menu = QtWidgets.QMenu("Themes", view_menu)
                    # safe call to factory
                    get_themes = getattr(HighlighterThemeFactory, "get_available_themes", None)
                    themes = []
                    if callable(get_themes):
                        try:
                            themes = get_themes()
                        except Exception as e:
                            logging.exception("Error getting themes: %s", e)

                    if not themes:
                        no_action = QtWidgets.QAction("No themes available", parent_widget)
                        no_action.setEnabled(False)
                        themes_menu.addAction(no_action)
                    else:
                        for theme_name in themes:
                            display_name = theme_name.replace('_', ' ').title()
                            action = QtWidgets.QAction(display_name, parent_widget)
                            # capture theme_name and call apply
                            action.triggered.connect(lambda checked, tn=theme_name: self.apply_theme_to_editor(tn))
                            themes_menu.addAction(action)
                    
                    themes_menu.setStyleSheet(self.menu_style)
                    view_menu.addMenu(themes_menu)
                except Exception as e:
                    logging.exception("Error building themes menu: %s", e)

                view_menu.setStyleSheet(self.menu_style)
                self._view_menu = view_menu  # Keep reference
                self._setup_menu_button(button, view_menu)
            elif button.objectName() == "Code":
                self.algorithmsMenu.setStyleSheet(self.menu_style)
                self._setup_menu_button(button, self.algorithmsMenu)
            elif button.objectName() == "Run":
                run_menu = QtWidgets.QMenu(self.centralwidget)
                run_menu.addAction("Run Code", lambda: self.code_runner.run_code())
                run_menu.addAction("Stop Running", lambda: Code_Runner.abort_run(self.code_runner))
                run_menu.setStyleSheet(self.menu_style)
                self._run_menu = run_menu  # Keep reference
                self._setup_menu_button(button, run_menu)
            elif button.objectName() == "Tools":
                tools_menu = QtWidgets.QMenu(self.centralwidget)
                tools_menu.addAction("Settings", lambda: self.show_settings_dialog(MainWindow=self.centralwidget.window()))
                tools_menu.addAction("Configure Shortcuts", lambda: self.shortcut_manager.show_config_dialog() if hasattr(self, 'shortcut_manager') else None)
                tools_menu.addSeparator()
                # Git commands submenu
                git_menu = QtWidgets.QMenu("Git", tools_menu)
                git_menu.addAction("Pull", lambda: self.git_manager.pull() if hasattr(self, 'git_manager') else None)
                git_menu.addAction("Push", lambda: self.git_manager.push() if hasattr(self, 'git_manager') else None)
                git_menu.addAction("Status", lambda: self.git_manager.status() if hasattr(self, 'git_manager') else None)
                git_menu.addAction("Commit && Push", lambda: self.git_manager.commit_and_push() if hasattr(self, 'git_manager') else None)
                git_menu.addSeparator()
                git_menu.addAction("Branches...", lambda: self.git_manager.show_branch_selector() if hasattr(self, 'git_manager') else None)
                git_menu.setStyleSheet(self.menu_style)
                tools_menu.addMenu(git_menu)
                tools_menu.setStyleSheet(self.menu_style)
                self._tools_menu = tools_menu  # Keep reference
                self._setup_menu_button(button, tools_menu)
            # For "Logo", no menu needed
            elif button.objectName() == "Logo":
                pass  # Logo button has no dropdown
            elif button.objectName() == "Navigate":
                navigate_menu = QtWidgets.QMenu(self.centralwidget)
                navigate_menu.addAction("Find", self.show_find_dialog)
                navigate_menu.addAction("Replace", self.show_replace_dialog)
                navigate_menu.setStyleSheet(self.menu_style)
                self._navigate_menu = navigate_menu  # Keep reference
                self._setup_menu_button(button, navigate_menu)
            elif button.objectName() == "Window":
                window_menu = QtWidgets.QMenu(self.centralwidget)
                if hasattr(editor.Utility_Functions, 'zoom_in') and hasattr(editor.Utility_Functions, 'zoom_out'):
                    window_menu.addAction("Zoom In", lambda: editor.Utility_Functions.zoom_in(self.plainTextEdit))
                    window_menu.addAction("Zoom Out", lambda: editor.Utility_Functions.zoom_out(self.plainTextEdit))
                window_menu.setStyleSheet(self.menu_style)
                self._window_menu = window_menu  # Keep reference
                self._setup_menu_button(button, window_menu)
            elif button.objectName() == "Help":
                help_menu = QtWidgets.QMenu(self.centralwidget)
                help_menu.addAction("About", self.show_about_dialog)
                help_menu.setStyleSheet(self.menu_style)
                self._help_menu = help_menu  # Keep reference
                self._setup_menu_button(button, help_menu)

    def setup_buttons(self):
        # Shortcut Buttons (Area 2)
        self.buttonLayout = QtWidgets.QHBoxLayout()
        self.buttonLayout.setSpacing(0)
        self.buttonLayout.setContentsMargins(0, 0, 0, 0)
        self.buttons = []

        def add_group(labels, icons):
            i=0
            for label in labels:
                # b = QtWidgets.QPushButton(label)
                # b.setObjectName("FunctionButton")
                # b.setStyleSheet(style.BUTTON_STYLE)
                # b.setCursor(Qt.PointingHandCursor)
                b = ButtonBuilder(label).set_name(label)\
                    .set_style(self.number_bar_button_style)\
                    .set_cursor(Qt.PointingHandCursor)\
                    .set_focus_policy(Qt.NoFocus)\
                    .set_icon(icons[i])\
                    .set_icon_size(26)\
                    .build()
                self.buttonLayout.addWidget(b)
                self.buttons.append(b)
                b.setCheckable(True)
                i+=1

        icons=[make_icon("shortcut.svg"), make_icon("settings.svg")]
        add_group(["1","2"], icons)
        #Settings and Shortcut 
        self.buttonLayout.addStretch(1)  
        # Open File, Open Folder, New File, Save File
        icons=[make_icon("openfile.svg"), make_icon("openfolder.svg"), make_icon("newfile.svg"), make_icon("savefile.svg")]
        add_group(["3", "4", "5","6"],icons)
        self.buttonLayout.addStretch(1)
        # Undo and Redo
        icons=[make_icon("undo.svg"), make_icon("redo.svg")]
        add_group(["7", "8"],icons)
        self.buttonLayout.addStretch(1)
        # Cut, Copy, Paste, Select All
        icons=[make_icon("cut.svg"), make_icon("copy.svg"), make_icon("paste.svg"), make_icon("selectall.svg")]
        add_group([ "9", "10", "11", "12"],icons)
        self.buttonLayout.addStretch(1)
        # AI Chatbot
        icons=[make_icon("aichat.svg")]
        add_group(["13"],icons)
        self.buttonLayout.addStretch(1)
        # Open Terminal, Run Code, Stop Code
        icons=[make_icon("terminal.svg"), make_icon("runcode.svg"), make_icon("stoprun.svg")]
        add_group(["14", "15","16"],icons)
        self.buttonLayout.addStretch(1)
        icons=[make_icon("comment.svg"), make_icon("multiline.svg"), make_icon("format.svg")]
        add_group(["17", "18", "19"],icons)  # Comment, Multi-line comment, Format
        self.buttonLayout.addStretch(1)
        # Find, Replace 
        icons=[make_icon("find.svg"), make_icon("replace.svg")]
        add_group(["20", "21"],icons)
        self.buttonLayout.addStretch(1)
        icons=[make_icon("zoomin.svg"), make_icon("zoomout.svg")]
        add_group(["22", "23"],icons)  # Zoom In, Zoom Out

        # pune layout-ul în grid
        self.gridLayout.addLayout(self.buttonLayout, 4, 0, 1, 2)
        
        
    def connect_buttons_list(self, MainWindow):
        BI = self.ButtonIndex  # Shorthand for button indices

        self.buttons[BI.PLACEHOLDER_1].setText("")
        self.buttons[BI.SETTINGS].setText("")
        self.buttons[BI.SETTINGS].clicked.connect(lambda: self.show_settings_dialog(MainWindow=MainWindow))
        
        # File operations
        self.buttons[BI.NEW_FILE].setText("")
        self.buttons[BI.NEW_FILE].clicked.connect(self.handle_new_file)
        self.buttons[BI.OPEN_FILE].setText("")
        self.buttons[BI.OPEN_FILE].clicked.connect(self.handle_open_file)
        self.buttons[BI.OPEN_FOLDER].setText("")
        self.buttons[BI.OPEN_FOLDER].clicked.connect(self.handle_open_folder)
        self.buttons[BI.SAVE_FILE].setText("")
        self.buttons[BI.SAVE_FILE].clicked.connect(self.handle_save_file)

        # Undo/Redo
        self.buttons[BI.UNDO].setText("")
        self.buttons[BI.REDO].setText("")
        self.buttons[BI.UNDO].clicked.connect(lambda: editor.Utility_Functions.undo(self.plainTextEdit))
        self.buttons[BI.REDO].clicked.connect(lambda: editor.Utility_Functions.redo(self.plainTextEdit))

        # Cut, Copy, Paste, Select All
        self.buttons[BI.CUT].setText("")
        self.buttons[BI.COPY].setText("")
        self.buttons[BI.PASTE].setText("")
        self.buttons[BI.SELECT_ALL].setText("")
        self.buttons[BI.CUT].clicked.connect(lambda: editor.Utility_Functions.cut(self.plainTextEdit))
        self.buttons[BI.COPY].clicked.connect(lambda: editor.Utility_Functions.copy(self.plainTextEdit))
        self.buttons[BI.PASTE].clicked.connect(lambda: editor.Utility_Functions.paste(self.plainTextEdit))
        self.buttons[BI.SELECT_ALL].clicked.connect(lambda: editor.Utility_Functions.select_all(self.plainTextEdit))

        # AI Chatbot
        self.buttons[BI.AI_CHATBOT].setText("")
        self.buttons[BI.AI_CHATBOT].clicked.connect(self.toggle_ai_chatbot_tab)

        # Terminal and Run controls
        self.buttons[BI.OPEN_TERMINAL].setText("")
        self.buttons[BI.OPEN_TERMINAL].clicked.connect(self.toggle_tab_widget)
        self.buttons[BI.RUN_CODE].setText("")
        self.buttons[BI.RUN_CODE].clicked.connect(lambda: self.code_runner.run_code())
        self.buttons[BI.STOP_RUNNING].setText("")
        self.buttons[BI.STOP_RUNNING].clicked.connect(lambda: Code_Runner.abort_run(self.code_runner))
        
        # Comment and Format
        self.buttons[BI.COMMENT].setText("")
        self.buttons[BI.COMMENT].clicked.connect(lambda: self.plainTextEdit.comment_line_or_selection())
        self.buttons[BI.MULTILINE_COMMENT].setText("")
        self.buttons[BI.MULTILINE_COMMENT].clicked.connect(lambda: self.plainTextEdit.text_edit.insert_multiple_line_comment())
        self.buttons[BI.FORMAT].setText("")
        self.buttons[BI.FORMAT].clicked.connect(lambda: self.plainTextEdit.format_code())

        # Find and Replace
        self.buttons[BI.FIND].setText("")
        self.buttons[BI.FIND].clicked.connect(lambda: self.show_find_dialog())
        self.buttons[BI.REPLACE].setText("")
        self.buttons[BI.REPLACE].clicked.connect(lambda: self.show_replace_dialog())

        # Zoom
        self.buttons[BI.ZOOM_IN].setText("")
        self.buttons[BI.ZOOM_OUT].setText("")
        self.buttons[BI.ZOOM_IN].clicked.connect(self.zoomIn)
        self.buttons[BI.ZOOM_OUT].clicked.connect(self.zoomOut)

        # Expose canonical Run/Stop buttons for CodeRunner status/highlight logic.
        self.run_button = self.buttons[BI.RUN_CODE]
        self.stop_button = self.buttons[BI.STOP_RUNNING]
        try:
            if hasattr(self, "code_runner") and self.code_runner is not None and hasattr(self.code_runner, "bind_ui_buttons"):
                self.code_runner.bind_ui_buttons()
        except Exception as e:
            logging.exception("Failed to bind code runner UI buttons: %s", e)

    def zoomIn(self):
        editor.Utility_Functions.zoom_in(self.plainTextEdit)
        
    def zoomOut(self):
        editor.Utility_Functions.zoom_out(self.plainTextEdit)

    def toggle_ai_chatbot_tab(self):
        # Assistant now lives in the right panel; keep this handler for legacy buttons.
        try:
            if hasattr(self, "plainTextEdit") and hasattr(self.plainTextEdit, "open_right_panel"):
                self.plainTextEdit.open_right_panel("Assistant")
        except Exception as e:
            logging.exception("Failed to toggle AI chatbot tab: %s", e)

    def setupUi(self, MainWindow):
 
        
        MainWindow.setObjectName("MainWindow")
        MainWindow.setEnabled(True)
        MainWindow.setMinimumSize(800, 500)  # Minimum size for responsive layout
        MainWindow.setWindowFlag(QtCore.Qt.FramelessWindowHint)  # Ascunde bara nativă
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.centralwidget.setStyleSheet("background-color: #344955;")
        MainWindow.setStyleSheet("background-color: #344955;")

        self.gridLayout = QtWidgets.QGridLayout(self.centralwidget)
        self.gridLayout.setObjectName("gridLayout")
        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.gridLayout.setSpacing(0)

        # Custom Title Bar
        self.title_bar = CustomTitleBar(MainWindow)
        self.gridLayout.addWidget(self.title_bar, 0, 0, 1, 2)
        self.gridLayout.addItem(QtWidgets.QSpacerItem(0, 4), 1, 0, 1, 2)

        # Actions (File + algorithms templates)
        self.add_algorithms_menu(MainWindow)

        # Restore original top menu design (pill section row + shortcut buttons row)
        self.add_sections()
        self.gridLayout.addWidget(self.section_bar, 2, 0, 1, 2)
        self.gridLayout.addItem(QtWidgets.QSpacerItem(0, 12), 3, 0, 1, 2)
        self.setup_buttons()
        self.gridLayout.addItem(QtWidgets.QSpacerItem(0, 8), 5, 0, 1, 2)

        # Core widgets
        self.code_runner = Code_Runner(self)
        self.plainTextEdit = editor.Editor(ui=self)
        self.document_stack = QStackedWidget()
        self.document_stack.setObjectName("document_stack")
        self.welcome_widget = WelcomeWidget(self)
        self.document_stack.addWidget(self.welcome_widget)
        self.document_stack.addWidget(self.plainTextEdit)
        self.document_stack.setCurrentWidget(self.welcome_widget)

        self.file_tab_bar = FileTab.File_Tab_Bar(ui = self)  # Use the custom tab bar class
        # After FileTab init, re-show the Welcome screen if we're in Beginner mode and no file is open.
        # Use QSettings directly: actionBeginnerMode is only created in setup_menu_bar(), which may not be called.
        try:
            settings = QtCore.QSettings("Tuc", "CppIDE")
            is_beginner = settings.value("ui_beginner_mode", True, type=bool)
            if is_beginner and self.file_tab_bar.count() == 0:
                self.show_welcome_view()
        except Exception as e:
            logging.exception("Failed to initialize welcome view: %s", e)

        # create Git manager (default repo = cwd; can be changed later)
        self.git_manager = GitManager(ui=self)

        # Wire menus and original toolbar buttons
        self.connect_buttons()
        self.connect_buttons_list(MainWindow)


         #Editor (Zona 4) - legat si de file navigator - Zona 3
        # self.plainTextEdit = editor.Editor() 

        self.editor_layout = QtWidgets.QVBoxLayout()
        self.editor_layout.setContentsMargins(0, 10, 0, 0)  # Adaugă 40px sus pentru a coborî editorul
        self.editor_layout.setSpacing(0)
        self.editor_layout.addWidget(self.file_tab_bar)
        self.editor_layout.addWidget(self.document_stack)


        self.editor_container = QtWidgets.QWidget() #container ca file bar sa fie doar deasupra editorului, nu si deasupra sidebar-ului cand e deschis
        self.editor_container.setLayout(self.editor_layout)
        self.editor_container.plainTextEdit = self.plainTextEdit
        self.editor_container.setStyleSheet("border: none; background: #344955;")

        # Initialize the file system model and tree view
        self.splitter, self.tree_view, self.file_model = initialize_sidebar_and_splitter(self.editor_container, self)
        
        # Create sidebar container with header and icon bar
        self.sidebar_container = QtWidgets.QWidget()
        self.sidebar_layout = QtWidgets.QVBoxLayout(self.sidebar_container)
        self.sidebar_layout.setContentsMargins(0, 0, 0, 0)
        self.sidebar_layout.setSpacing(0)

        # Create header (compact, modern)
        self.sidebar_header = QtWidgets.QWidget()
        self.sidebar_header.setFixedHeight(48)
        self.sidebar_header.setStyleSheet(SIDEBAR_HEADER_STYLE)
        header_layout = QtWidgets.QHBoxLayout(self.sidebar_header)
        header_layout.setContentsMargins(16, 0, 0, 0)
        header_layout.setSpacing(0)
        title_label = QtWidgets.QLabel("EXPLORER")
        title_label.setStyleSheet(EXPLORER_TITLE_STYLE)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        # --- Butoane funcționale ---
        self.move_btn = QtWidgets.QPushButton("⇄")
        self.move_btn.setToolTip("Mută Explorer-ul stânga/dreapta")
        self.move_btn.setFixedSize(36, 36)
        self.move_btn.setStyleSheet(MOVE_BUTTON_STYLE)
        self.close_btn = QtWidgets.QPushButton("❌")
        self.close_btn.setToolTip("Închide Explorer-ul")
        self.close_btn.setFixedSize(36, 36)
        self.close_btn.setStyleSheet(CLOSE_BUTTON_STYLE)
        header_layout.addWidget(self.move_btn)
        header_layout.addWidget(self.close_btn)
        # --- Funcționalitate butoane ---

        self.close_btn.clicked.connect(lambda: self.sidebar_container.hide())
        # Shortcut Ctrl+B pentru a arăta/ascunde Explorer-ul
        # QtWidgets.QShortcut(QtGui.QKeySequence("Ctrl+B"), MainWindow, self.toggle_sidebar) # Commented out old shortcut
        # Mutare Explorer stânga/dreapta
        def move_sidebar():
            idx = self.splitter.indexOf(self.sidebar_container)
            count = self.splitter.count()
            if idx == 0 and count > 1:
                self.splitter.insertWidget(1, self.sidebar_container)
            else:
                self.splitter.insertWidget(0, self.sidebar_container)
        self.move_btn.clicked.connect(move_sidebar)

        # Create icon bar (modern, compact)
        self.sidebar_icon_bar = QtWidgets.QWidget()
        self.sidebar_icon_bar.setFixedHeight(44)
        self.sidebar_icon_bar.setStyleSheet(SIDEBAR_ICON_BAR_STYLE)
        icon_layout = QtWidgets.QHBoxLayout(self.sidebar_icon_bar)
        icon_layout.setContentsMargins(8, 0, 0, 0)
        icon_layout.setSpacing(0)
        refresh_btn = QtWidgets.QPushButton("⟳")
        refresh_btn.setToolTip("Refresh")
        new_file_btn = QtWidgets.QPushButton("＋")
        new_file_btn.setToolTip("New File")
        new_folder_btn = QtWidgets.QPushButton("🗀")
        new_folder_btn.setToolTip("New Folder")
        icon_layout.addWidget(refresh_btn)
        icon_layout.addWidget(new_file_btn)
        icon_layout.addWidget(new_folder_btn)
        icon_layout.addStretch()

        # Conectez butoanele la funcții
        refresh_btn.clicked.connect(self.refresh_file_explorer)
        new_file_btn.clicked.connect(self.create_new_file_in_root)
        new_folder_btn.clicked.connect(self.create_new_folder_in_root)

        # Add header and icon bar to sidebar layout
        self.sidebar_layout.addWidget(self.sidebar_header)
        self.sidebar_layout.addWidget(self.sidebar_icon_bar)

        # Creez un container pentru QTreeView și spacer
        self.tree_area = QtWidgets.QWidget()
        self.tree_area_layout = QtWidgets.QVBoxLayout(self.tree_area)
        self.tree_area_layout.setContentsMargins(0, 0, 0, 0)
        self.tree_area_layout.setSpacing(0)
        self.tree_area.setSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Expanding)

        self.tree_view.setParent(None)
        self.tree_view.setSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Expanding)
        self.sidebar_spacer = QtWidgets.QWidget()
        self.sidebar_spacer.setSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Expanding)

        self.tree_area_layout.addWidget(self.tree_view)
        self.tree_area_layout.addWidget(self.sidebar_spacer)
        self.sidebar_layout.addWidget(self.tree_area)
        self.sidebar_layout.setStretch(0, 0)  # header
        self.sidebar_layout.setStretch(1, 0)  # icon bar
        self.sidebar_layout.setStretch(2, 1)  # tree_area (ocupă tot spațiul)

        # La început, ascund spacer-ul
        self.sidebar_spacer.hide()

        # Funcții pentru a arăta/ascunde QTreeView sau spacer
        def show_tree_view():
            self.tree_view.show()
            self.sidebar_spacer.hide()
        def hide_tree_view():
            self.tree_view.hide()
            self.sidebar_spacer.show()
        self.show_tree_view = show_tree_view
        self.hide_tree_view = hide_tree_view

        # Remove margin from sidebar_container
        self.sidebar_container.setStyleSheet(SIDEBAR_CONTAINER_STYLE)

        # Remove the first widget (tree_view) from splitter and add sidebar_container
        self.splitter.insertWidget(0, self.sidebar_container)
        self.splitter.setStyleSheet(SPLITTER_STYLE)
        
        # Set minimum widths to prevent widgets from being squished too small
        self.sidebar_container.setMinimumWidth(180)
        self.editor_container.setMinimumWidth(300)
        
        self.splitter.setSizes(self._calculate_main_splitter_sizes())

        self.terminal = TerminalWidget()  # Use the custom terminal class 
        self.terminal.installEventFilter(self)  # Install event filter for terminal input handling

        # Assistant lives in the right panel; no bottom Assistant tab.
        self.chat_widget = None

        self.tab_widget = QtWidgets.QTabWidget()
        self.tab_widget.setObjectName("tab_widget")
        self.tab_widget.addTab(self.terminal, "Terminal")
        self.tab_widget.addTab(self.code_runner.output, "Output")
        self.tab_widget.addTab(self.code_runner.input, "Program Input")
        
        self.code_runner.output_tab_number = self.tab_widget.indexOf(self.code_runner.output)

        # Output is a core beginner surface; keep it visible.
        self.tab_widget.setTabVisible(self.code_runner.output_tab_number, True)
        self.tab_widget.setStyleSheet(TAB_WIDGET_STYLE)

        self.terminal_splitter = QSplitter(Qt.Vertical)
        self.terminal_splitter.addWidget(self.splitter)
        self.terminal_splitter.addWidget(self.tab_widget)
        self.terminal_splitter.setSizes(self._calculate_terminal_splitter_sizes())
        self.terminal_splitter.setStyleSheet(SPLITTER_STYLE)

        # Main content (editor + bottom panel) occupies the remaining space.
        self.gridLayout.addWidget(self.terminal_splitter, 6, 0, 1, 2)

        # Status Bar at the bottom
        self.status_bar = StatusBar()
        self.gridLayout.addWidget(self.status_bar, 8, 0, 1, 2)
        
        # Connect editor signals to status bar
        self.plainTextEdit.cursorPositionChanged.connect(self.status_bar.update_cursor_position)
        self.plainTextEdit.selectionChanged.connect(self.status_bar.update_selection_info)

        # Creez un label pentru root folder
        self.root_folder_label = QtWidgets.QLabel()
        self.root_folder_label.setStyleSheet(ROOT_FOLDER_LABEL_STYLE)
        self.root_folder_label.setText("")
        self.sidebar_layout.insertWidget(2, self.root_folder_label)  # Adaugă deasupra tree_area

        # Explorer search box (filter files)
        self.explorer_search = QtWidgets.QLineEdit()
        self.explorer_search.setPlaceholderText("Search files…")
        self.explorer_search.setClearButtonEnabled(True)
        self.explorer_search.setStyleSheet(EXPLORER_SEARCH_STYLE)
        self.sidebar_layout.insertWidget(3, self.explorer_search)
        try:
            if hasattr(self.tree_view, "_proxy_model"):
                self.explorer_search.textChanged.connect(self.tree_view._proxy_model.set_search_text)
        except Exception as e:
            logging.exception("Failed to connect explorer search: %s", e)

        # În setupUi, după crearea self.tree_view și self.root_folder_label:
        self.tree_view.setStyleSheet(TREE_VIEW_STYLE)

        self.file_tab_bar.tabClicked.connect(self.on_tab_clicked)

        MainWindow.setCentralWidget(self.centralwidget)
        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

        # Command Palette (Ctrl+Shift+P)
        self.command_palette = CommandPaletteDialog(
            parent=MainWindow,
            commands=[
                ("Run", lambda: self.code_runner.run_code()),
                ("Open Folder", self.handle_open_folder),
                ("Format File", lambda: self.plainTextEdit.format_code()),
                ("Toggle Terminal", self.toggle_tab_widget),
                ("Ask Assistant", lambda: self.plainTextEdit.open_right_panel("Assistant")),
                ("Fold all", lambda:self.plainTextEdit.foldAll()),
                ("Unfold all", lambda: self.plainTextEdit.unfoldAll())
            ],
        )
        QtWidgets.QShortcut(QtGui.QKeySequence("Ctrl+Shift+P"), MainWindow, activated=self.show_command_palette)

        # Apply beginner mode default visibility (use QSettings; actionBeginnerMode may not exist if setup_menu_bar wasn't called)
        try:
            settings = QtCore.QSettings("Tuc", "CppIDE")
            is_beginner = settings.value("ui_beginner_mode", True, type=bool)
            self.set_beginner_mode(is_beginner)
        except Exception as e:
            logging.exception("Failed to apply beginner mode setting: %s", e)

        # Install event filter for responsive resize handling
        self._main_window = MainWindow
        MainWindow.installEventFilter(self)

    def show_about_dialog(self):
        QtWidgets.QMessageBox.about(self.centralwidget, "About C++ IDE",
                                    "This is a C++ IDE created with PyQt5.\n"
                                    "Version: 1.0\n"
                                    "Developed by: Tuc++ SRL") # Replace with actual name

    #Functiile Handler pt functiile din FileSystem/file_methods.py
    
    
    def toggle_sidebar(self):
        if self.sidebar_container.isVisible():
            self.sidebar_container.hide()
        else:
            self.sidebar_container.show()
    
    def apply_theme_to_editor(self, theme_name):
        """Apply the selected theme to editor instances (file_tab_bar.editors, plainTextEdit, document_stack)."""
        try:
            applied = False

            def schedule_apply(w):
                nonlocal applied
                if not w:
                    return
                # prefer editor.apply_theme (handles persistence + init)
                if hasattr(w, "apply_theme") and callable(getattr(w, "apply_theme")):
                    QtCore.QTimer.singleShot(0, lambda wn=w: wn.apply_theme(theme_name))
                    applied = True
                    return
                # fallback to theme_manager
                if hasattr(w, "theme_manager") and getattr(w, "theme_manager", None):
                    QtCore.QTimer.singleShot(0, lambda wn=w: wn.theme_manager.set_theme(theme_name))
                    applied = True
                    return
                # last resort: ensure highlighter exists then apply
                if hasattr(w, "set_highlighter") and callable(getattr(w, "set_highlighter")):
                    try:
                        QtCore.QTimer.singleShot(0, lambda wn=w: (wn.set_highlighter(), getattr(wn, "theme_manager", None) and wn.theme_manager.set_theme(theme_name)))
                        applied = True
                    except Exception as e:
                        logging.debug("Could not schedule theme via set_highlighter: %s", e)

            # 1) try File_Tab_Bar.editors (explicit storage of tab editors)
            ftb = getattr(self, "file_tab_bar", None)
            if ftb and hasattr(ftb, "editors"):
                try:
                    for editor_widget in list(ftb.editors.values()):
                        schedule_apply(editor_widget)
                except Exception as e:
                    logging.debug("Error applying theme to file tab bar editors: %s", e)

            # 2) main plainTextEdit / editor host
            schedule_apply(getattr(self, "plainTextEdit", None))

            # 3) widgets in document_stack (if used)
            ds = getattr(self, "document_stack", None)
            if ds:
                try:
                    for i in range(ds.count()):
                        schedule_apply(ds.widget(i))
                except Exception as e:
                    logging.debug("Error applying theme to document stack widgets: %s", e)

            if not applied:
                QMessageBox.information(self.centralwidget, "Theme", f"No editor instances found to apply theme '{theme_name}'.")
        except Exception as e:
            QMessageBox.warning(self.centralwidget, "Theme Error", f"Failed to apply theme: {e}")
   
    def handle_new_file(self):
        # Deschide dialogul Save As
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getSaveFileName(
            self.centralwidget,
            "Create New File",
            "",
            "All Files (*);;Text Files (*.txt);;C++ Files (*.cpp)",
            options=options
        )
        if file_path:
            # Extrage numele fișierului fără extensie
            base_name = os.path.basename(file_path)
            name_no_ext, ext = os.path.splitext(base_name)
            parent_dir = os.path.dirname(file_path)
            folder_path = os.path.join(parent_dir, name_no_ext.capitalize())  # Prima literă mare
            # Creează folderul dacă nu există
            try:
                os.makedirs(folder_path, exist_ok=True)
            except Exception as e:
                QMessageBox.critical(self.centralwidget, "Error", f"Could not create folder: {e}")
                return
            # Creează fișierul în folderul nou
            new_file_path = os.path.join(folder_path, base_name)
            if os.path.exists(new_file_path):
                QMessageBox.warning(self.centralwidget, "File Exists", "A file with that name already exists in the folder.")
                return
            try:
                with open(new_file_path, 'w') as f:
                    f.write("")
            except Exception as e:
                QMessageBox.critical(self.centralwidget, "Error", f"Could not create file: {e}")
                return
            # Deschide fișierul nou în editor
            self.handle_open_file_path(new_file_path)
            # Dacă folderul e nou, actualizează Explorer-ul
            self.file_model.setRootPath(folder_path)
            root_idx = self.file_model.index(folder_path)
            if hasattr(self.tree_view, "_proxy_model"):
                root_idx = self.tree_view._proxy_model.mapFromSource(root_idx)
            self.tree_view.setRootIndex(root_idx)
            self.tree_view.show()
            editor = self.plainTextEdit.text_edit
            if not editor.isVisible():
                editor.parentWidget().show()  # Show the parent/container
                editor.show()

            self.update_root_folder_label()

    def handle_open_file_path(self, file_path):
        if not file_path:
            return
        # Ensure editor is visible (hide Welcome screen)
        self.show_editor_view()

        if file_path.lower().endswith('.pdf'):
            self.open_pdf_document(file_path)
            return

        with open(file_path, 'r') as file:
            content = file.read()
        if file_path not in self.file_tab_bar.opened_files:
            self.file_tab_bar.add_new_tab(
                name=os.path.basename(file_path),
                file_path=file_path,
                content=content,
                saved=True
            )
        else:
            index = self.file_tab_bar.opened_files.index(file_path)
            self.file_tab_bar.tab_switch(index)
        self.highlight_in_explorer(file_path)
        
        # Update status bar with file info
        self.update_status_bar_for_file(file_path, content)

    def handle_save_file(self):
        """Handle the Save File action."""

        current_index = self.file_tab_bar.currentIndex()
        if current_index < 0:
            return
        # file_state = self.file_tab_bar.file_states[current_index]


        # Call the save_file function
        file_path, saved = fm.save_file(
            self.plainTextEdit.text_edit,
            self.plainTextEdit.text_edit.file_path,
            self.plainTextEdit.text_edit.saved,
            self.plainTextEdit.highlighter
        )

        # Update the file state
        self.plainTextEdit.text_edit.file_path = file_path
        self.plainTextEdit.text_edit.saved = saved
        self.file_tab_bar.mark_tab_saved(current_index)

    def handle_save_file_as(self):
        """Handle the Save File As action."""
        current_index = self.file_tab_bar.currentIndex()
        if current_index < 0:
            return

        file_path, saved = fm.save_as_file(
            self.plainTextEdit.text_edit,
            self.plainTextEdit.text_edit.file_path
        )

        if file_path is None:
            return
        
        # Update the file state
        self.plainTextEdit.text_edit.file_path = file_path
        self.plainTextEdit.text_edit.saved = saved
        self.file_tab_bar.mark_tab_saved(current_index)

        # Update the tab name
        self.file_tab_bar.setTabText(current_index, os.path.basename(file_path))
        self.file_tab_bar.mark_tab_saved(current_index)

    def handle_open_folder(self):
        # Remember root path before opening to detect if a folder was actually selected
        old_root = self.file_model.rootPath()
        open_folder(self.file_model, self.tree_view, self)
        new_root = self.file_model.rootPath()

        if not self.sidebar_container.isVisible():
            self.sidebar_container.show()
        self.update_root_folder_label()

        # If a new folder was selected, close welcome and try to open first .cpp file
        if new_root and new_root != old_root:
            # Search for .cpp files in the folder
            cpp_files = glob.glob(os.path.join(new_root, "*.cpp"))
            cpp_files.sort()  # Sort alphabetically

            if cpp_files:
                # Open the first .cpp file found
                self.handle_open_file_path(cpp_files[0])
            else:
                # No .cpp files found - just show blank editor (hide welcome)
                self.show_editor_view()

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "C++ IDE"))
        # Set menu titles (for algorithms)
        self.algorithmsMenu.setTitle(_translate("MainWindow", "Algorithms"))
        self.menuSorting.setTitle(_translate("MainWindow", "Sorting"))
        self.menuSearching.setTitle(_translate("MainWindow", "Searching"))
        self.menuDataStructures.setTitle(_translate("MainWindow", "Data Structures"))
        self.menuGraphAlgorithms.setTitle(_translate("MainWindow", "Graph Algorithms"))
        self.menuDynamicProgramming.setTitle(_translate("MainWindow", "Dynamic Programming"))
        self.menuOther.setTitle(_translate("MainWindow", "Other"))
        
        # Set action titles
        self.actionBubbleSort.setText(_translate("MainWindow", "Bubble Sort"))
        self.actionInsertionSort.setText(_translate("MainWindow", "Insertion Sort"))
        self.actionQuickSort.setText(_translate("MainWindow", "Quick Sort"))
        self.actionMergeSort.setText(_translate("MainWindow", "Merge Sort"))
        
        self.actionBinarySearch.setText(_translate("MainWindow", "Binary Search"))
        self.actionLinearSearch.setText(_translate("MainWindow", "Linear Search"))
        
        self.actionLinkedList.setText(_translate("MainWindow", "Linked List"))
        self.actionStack.setText(_translate("MainWindow", "Stack"))
        self.actionQueue.setText(_translate("MainWindow", "Queue"))
        
        self.actionBFS.setText(_translate("MainWindow", "BFS"))
        self.actionDFS.setText(_translate("MainWindow", "DFS"))
        
        self.actionFibonacci.setText(_translate("MainWindow", "Fibonacci"))
        self.actionKnapsack.setText(_translate("MainWindow", "Knapsack"))
        
        self.actionDijkstra.setText(_translate("MainWindow", "Dijkstra"))
        self.actionFloydWarshall.setText(_translate("MainWindow", "Floyd-Warshall"))
        self.actionBellmanFord.setText(_translate("MainWindow", "Bellman-Ford"))

        self.actionPrimeCheck.setText(_translate("MainWindow", "Prime Check"))
        self.actionGCD.setText(_translate("MainWindow", "GCD"))

        #Set menu titles (for files)
        self.fileMenu.setTitle(_translate("MainWindow", "File"))
        self.actionNewFile.setText(_translate("MainWindow", "New File"))
        self.actionOpenFile.setText(_translate("MainWindow", "Open File"))
        self.actionSaveFile.setText(_translate("MainWindow", "Save File"))
        self.actionSaveFileAs.setText(_translate("MainWindow", "Save File As"))
        self.actionOpenFolder.setText(_translate("MainWindow", "Open Folder"))

    def eventFilter(self, obj, event):
        """Event filter for handling custom events including window resize."""
        if event.type() == QtCore.QEvent.Resize and obj == self._main_window:
            self._on_window_resize()
        return super().eventFilter(obj, event)

    def _on_window_resize(self):
        """Handle window resize to maintain responsive proportions."""
        if not hasattr(self, 'splitter') or not hasattr(self, 'terminal_splitter'):
            return
        
        # Only update if user hasn't manually adjusted (check if proportions are roughly maintained)
        # This prevents overriding user's manual splitter adjustments
        if hasattr(self, '_last_resize_width'):
            current_sizes = self.splitter.sizes()
            if sum(current_sizes) > 0:
                current_sidebar_ratio = current_sizes[0] / sum(current_sizes)
                # If user manually adjusted sidebar to be very different, respect that
                if current_sidebar_ratio < 0.1 or current_sidebar_ratio > 0.4:
                    return
        
        # Update splitter sizes based on new window size
        total_width = self.centralwidget.width()
        total_height = self.centralwidget.height()
        
        if total_width > 0:
            self.splitter.setSizes(self._calculate_main_splitter_sizes(total_width))
            self._last_resize_width = total_width
        
        if total_height > 0:
            self.terminal_splitter.setSizes(self._calculate_terminal_splitter_sizes(total_height))

    def changeEditor(self, new_editor):
        self.plainTextEdit.hide_editor()
        self.plainTextEdit = new_editor
        self.plainTextEdit.show_editor()

    def show_document_widget(self, widget):
        if not hasattr(self, "document_stack"):
            return
        index = self.document_stack.indexOf(widget)
        if index == -1:
            self.document_stack.addWidget(widget)
            index = self.document_stack.indexOf(widget)
        self.document_stack.setCurrentIndex(index)

    def show_editor_host(self):
        self.show_document_widget(self.plainTextEdit)

    def remove_document_widget(self, widget):
        if not hasattr(self, "document_stack"):
            return
        index = self.document_stack.indexOf(widget)
        if index != -1:
            self.document_stack.removeWidget(widget)
            widget.setParent(None)

    def refresh_file_explorer(self):
        # Reîncarcă folderul curent în QTreeView
        root_path = self.file_model.rootPath()
        self.file_model.setRootPath("")  # Reset temporar
        self.file_model.setRootPath(root_path)
        self.tree_view.setRootIndex(self.file_model.index(root_path))
        self.update_root_folder_label()

    def create_new_file_in_root(self):
        root_path = self.file_model.rootPath()
        if not root_path:
            QMessageBox.warning(self.centralwidget, "No Folder", "No folder is currently open.")
            return
        dlg = CustomInputDialog("New File", "Enter file name:", self.centralwidget)
        if dlg.exec_() == QDialog.Accepted:
            file_name = dlg.getText()
            if file_name:
                file_path = os.path.join(root_path, file_name)
                if os.path.exists(file_path):
                    QMessageBox.warning(self.centralwidget, "File Exists", "A file with that name already exists.")
                    return
                try:
                    with open(file_path, 'w') as f:
                        f.write("")
                    self.refresh_file_explorer()
                except Exception as e:
                    QMessageBox.critical(self.centralwidget, "Error", f"Could not create file: {e}")

    def create_new_folder_in_root(self):
        root_path = self.file_model.rootPath()
        if not root_path:
            QMessageBox.warning(self.centralwidget, "No Folder", "No folder is currently open.")
            return
        dlg = CustomInputDialog("New Folder", "Enter folder name:", self.centralwidget)
        if dlg.exec_() == QDialog.Accepted:
            folder_name = dlg.getText()
            if folder_name:
                folder_path = os.path.join(root_path, folder_name)
                if os.path.exists(folder_path):
                    QMessageBox.warning(self.centralwidget, "Folder Exists", "A folder with that name already exists.")
                    return
                try:
                    os.makedirs(folder_path)
                    self.refresh_file_explorer()
                except Exception as e:
                    QMessageBox.critical(self.centralwidget, "Error", f"Could not create folder: {e}")

    def handle_open_file(self):
        file_path, _ = fm.open_file(self)
        if file_path:
            self.handle_open_file_path(file_path)

    def open_pdf_document(self, file_path):
        file_name = os.path.basename(file_path)
        if file_path not in self.file_tab_bar.opened_files:
            self.file_tab_bar.add_new_tab(
                name=file_name,
                file_path=file_path,
                saved=True,
                tab_type="pdf"
            )
        else:
            index = self.file_tab_bar.opened_files.index(file_path)
            self.file_tab_bar.tab_switch(index)
        self.highlight_in_explorer(file_path)

    def highlight_in_explorer(self, file_path):
        if hasattr(self, 'file_model') and self.file_model:
            file_index = self.file_model.index(file_path)
            if file_index.isValid():
                self.tree_view.setCurrentIndex(file_index)
                self.tree_view.scrollTo(file_index)
        self.update_root_folder_label()

    def update_root_folder_label(self):
        root_path = self.file_model.rootPath()
        if root_path:
            folder_name = os.path.basename(os.path.normpath(root_path))
            self.root_folder_label.setText(folder_name)
        else:
            self.root_folder_label.setText("")

    def show_find_dialog(self):
        dialog = FindDialog(self.centralwidget)
        dialog.findNext.connect(self.find_text)
        dialog.exec_()
        
    def show_replace_dialog(self):
        dialog = ReplaceDialog(self.centralwidget)
        dialog.findNext.connect(self.find_text)
        dialog.replace.connect(self.replace_text)
        dialog.replaceAll.connect(self.replace_all_text)
        dialog.exec_()
        
    def find_text(self, text, whole_words, case_sensitive):
        editor = self.plainTextEdit.text_edit
        cursor = editor.textCursor()
        
        # Start searching from the current position
        doc = editor.document()
        find_flags = QtGui.QTextDocument.FindFlags()
        
        if case_sensitive:
            find_flags |= QtGui.QTextDocument.FindCaseSensitively
        if whole_words:
            find_flags |= QtGui.QTextDocument.FindWholeWords
            
        # If we're at the end of a selection, start from cursor position
        if cursor.hasSelection() and cursor.selectionEnd() == cursor.position():
            cursor.clearSelection()
            editor.setTextCursor(cursor)
            
        # Find the next occurrence
        found_cursor = doc.find(text, cursor, find_flags)
        
        if not found_cursor.isNull():
            editor.setTextCursor(found_cursor)
        else:
            # If not found from cursor, try from start
            cursor.movePosition(QtGui.QTextCursor.Start)
            found_cursor = doc.find(text, cursor, find_flags)
            if not found_cursor.isNull():
                editor.setTextCursor(found_cursor)
                
    def replace_text(self, replace_with):
        editor = self.plainTextEdit.text_edit
        cursor = editor.textCursor()
        if cursor.hasSelection():
            cursor.insertText(replace_with)
            editor.setTextCursor(cursor)
            
    def replace_all_text(self, find_text, replace_with, whole_words, case_sensitive):
        editor = self.plainTextEdit.text_edit
        cursor = editor.textCursor()
        
        # Start from the beginning
        cursor.movePosition(QtGui.QTextCursor.Start)
        editor.setTextCursor(cursor)
        
        # Set find flags
        find_flags = QtGui.QTextDocument.FindFlags()
        if case_sensitive:
            find_flags |= QtGui.QTextDocument.FindCaseSensitively
        if whole_words:
            find_flags |= QtGui.QTextDocument.FindWholeWords
            
        # Start a single undo operation
        cursor.beginEditBlock()
        
        while True:
            found_cursor = editor.document().find(find_text, cursor, find_flags)
            if found_cursor.isNull():
                break
            
            found_cursor.insertText(replace_with)
            cursor = found_cursor
            
        cursor.endEditBlock()
        
    def on_tab_clicked(self, index):
        """Handle tab click events. Currently a placeholder for future functionality."""
        pass
        
    def update_status_bar_for_file(self, file_path, content=None):
        """Update the status bar with information about the current file."""
        if not hasattr(self, 'status_bar'):
            return
            
        # Update language mode based on file extension
        self.status_bar.detect_language_from_file(file_path)
            
        # Update file status
        if file_path:
            file_name = os.path.basename(file_path)
            self.status_bar.update_file_status(f"Opened: {file_name}")
        else:
            self.status_bar.update_file_status("New File")
            
    def reconnect_status_bar_signals(self):
        """Reconnect status bar signals to the current editor."""
        if not hasattr(self, 'status_bar'):
            return
            
        # Connect editor signals to status bar
        try:
            self.plainTextEdit.cursorPositionChanged.disconnect()
            self.plainTextEdit.selectionChanged.disconnect()
        except (TypeError, RuntimeError):
            # Signals may not be connected; ignore disconnect errors
            pass
            
        self.plainTextEdit.cursorPositionChanged.connect(self.status_bar.update_cursor_position)
        self.plainTextEdit.selectionChanged.connect(self.status_bar.update_selection_info)
        
        # Emit initial cursor position
        if hasattr(self.plainTextEdit, 'text_edit'):
            self.plainTextEdit.text_edit.emit_cursor_position()

    def show_settings_dialog(self, MainWindow):
        self.settings_dialogue = SettingsDialog(MainWindow, self.plainTextEdit)

        self.settings_dialogue.exec_()

    def toggle_tab_widget(self):
        
        if self.tab_widget.isVisible():
            self.tab_widget.hide()
        else:
            self.tab_widget.show()
# Legacy classes moved to separate modules:
# - CustomInputDialog -> App.Widgets.Dialogs.CustomInputDialog
# - ButtonBuilder -> App.UI.ButtonBuilder