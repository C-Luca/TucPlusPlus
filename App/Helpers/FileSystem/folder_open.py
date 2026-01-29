from PyQt5.QtWidgets import (
    QFileSystemModel,
    QTreeView,
    QSplitter,
    QFileDialog,
    QMessageBox,
    QMenu,
    QInputDialog,
)
from PyQt5.QtCore import QDir, Qt, QSortFilterProxyModel
from PyQt5.QtGui import QIcon
import os
import sys
import shutil
import subprocess
import logging


def _icon_path(rel_path: str) -> str:
    # Resolve icons relative to repo root.
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    return os.path.join(base, rel_path)


class ExplorerFilterProxyModel(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.search_text = ""
        self.show_build_outputs = False

    def set_search_text(self, text: str):
        self.search_text = (text or "").strip().lower()
        self.invalidateFilter()

    def set_show_build_outputs(self, enabled: bool):
        self.show_build_outputs = bool(enabled)
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row, source_parent):
        model = self.sourceModel()
        idx = model.index(source_row, 0, source_parent)
        if not idx.isValid():
            return True

        name = (model.fileName(idx) or "")
        lower = name.lower()
        is_dir = model.isDir(idx)

        if not self.show_build_outputs:
            if lower.endswith(".exe"):
                return False
            if is_dir and lower in {"build", "cmake-build-debug", "cmake-build-release", ".vs", ".idea"}:
                return False

        if self.search_text:
            # Keep directories visible so users can navigate; filter files by substring match.
            if not is_dir and self.search_text not in lower:
                return False

        return True

class CustomFileSystemModel(QFileSystemModel):
    def data(self, index, role=Qt.DisplayRole):
        if role == Qt.DecorationRole:
            file_path = self.filePath(index)
            lower = file_path.lower()
            if lower.endswith(('.cpp', '.h', '.hpp')):
                return QIcon(_icon_path(os.path.join("Utils", "Constants", "icons", "c++icon.png")))
            if lower.endswith('.txt'):
                return QIcon.fromTheme("text-x-generic")
        return super().data(index, role)

#In general am lasat si descrierile pe care mi le-a mai dat copilot la inceputul functiilor in order to better get the idea
#sincer e putin cam messy codul pt ca am incercat sa pun cat mai mult din el in functii ca dupa sa fie mai usor de adaptat
#o sa fie o durere imensa sa refacem designul F
def initialize_sidebar_and_splitter(editor, main_window):
    """
    Initialize the sidebar (file tree) and splitter layout.
    Args:
        MainWindow: The main application window.
        editor: The main editor (QPlainTextEdit).
    Returns:
        splitter: The QSplitter containing the sidebar and editor.
        tree_view: The QTreeView for the file tree.
        file_model: The QFileSystemModel for the file system.
    
    """
    
    # Initialize the file system model
    file_model = CustomFileSystemModel()
    file_model.setFilter(QDir.AllDirs | QDir.NoDotAndDotDot | QDir.Files) #filtring in order to only show directories -
                                                                          #it would be dumb to show files even though we specifically want to open a folder lmao                                          
    # Initialize the tree view
    tree_view = QTreeView()
    proxy = ExplorerFilterProxyModel(tree_view)
    proxy.setSourceModel(file_model)
    tree_view._proxy_model = proxy  # used by window.py for search/toggles
    tree_view.setModel(proxy)
    tree_view.setMinimumWidth(200)  # Set a minimum width for the sidebar
    tree_view.hide()  # Hide it by default - it will be shown when we open a folder

    # Ascund header-ul și măresc fontul pentru item-uri
    tree_view.header().setVisible(False)
    tree_view.setHeaderHidden(True)
    tree_view.setStyleSheet("QTreeView { background: #23272b; color: #e0e0e0; border: none; font-size: 17px; } QTreeView::item:selected { background: #31363b; color: #78A083; }")

    # Show only the name column - without it we would have also seen some irrelevant bs
    for column in range(1, file_model.columnCount()):
        tree_view.hideColumn(column)

    # Connect the "doubleClick" function in order to be able to open the files from the sidebar
    tree_view.doubleClicked.connect(lambda index: open_file_from_sidebar(index, tree_view, file_model, main_window))

    # Context menu actions (expected basics)
    tree_view.setContextMenuPolicy(Qt.CustomContextMenu)
    tree_view.customContextMenuRequested.connect(lambda pos: _show_context_menu(pos, tree_view, file_model, main_window))

    # editor.setMinimumSize(1000, 1000)  # setat manual pt ca din nush ce motiv editorul se face foarte mic din cauza functiei .addWidget(editor)
    # Initialize the splitter
    splitter = QSplitter()
    splitter.addWidget(tree_view)  # Add the sidebar
    splitter.addWidget(editor)  # Add the editor

    return splitter, tree_view, file_model

def open_folder(file_model, tree_view, main_window=None):
    """
    Open a folder and update the sidebar with its contents.
    Args:
        file_model: The QFileSystemModel for the file system.
        tree_view: The QTreeView for the file tree.
    """
    folder_path = QFileDialog.getExistingDirectory(None, "Select Folder")
  # Hide the sidebar if no folder is selected
    if folder_path:
        #print(f"Selected folder: {folder_path}")
        file_model.setRootPath(folder_path) #set root <=> we will see the rest of the files relative to the selected folder
        root_idx = file_model.index(folder_path)
        if hasattr(tree_view, "_proxy_model"):
            root_idx = tree_view._proxy_model.mapFromSource(root_idx)
        tree_view.setRootIndex(root_idx)
        tree_view.show() # Show the sidebar when a folder is opened
        # Ascund header-ul și măresc fontul pentru item-uri după fiecare open_folder
        tree_view.header().setVisible(False)
        tree_view.setHeaderHidden(True)
        tree_view.setStyleSheet("QTreeView { background: #23272b; color: #e0e0e0; border: none; font-size: 22px; } QTreeView::item:selected { background: #31363b; color: #78A083; }")
        
        #update repo path to opened folder - doesnt really seem to work yet
        if main_window and hasattr(main_window, 'git_manager'):
            try:
                main_window.git_manager.set_repo_path(folder_path)
            except Exception:
                pass
        return
    # tree_view.hide()  # Hide the sidebar if no folder is selected

def open_file_from_sidebar(index, tree_view, file_model, main_window):
    """
    Open a file from the sidebar when double-clicked and add it to the file bar.
    Args:
        index: The QModelIndex of the clicked item.
        file_model: The QFileSystemModel for the file system.
        main_window: The main window instance (Ui_MainWindow).
    """
    if hasattr(tree_view, "_proxy_model"):
        index = tree_view._proxy_model.mapToSource(index)
    file_path = file_model.filePath(index)
    file_extension = file_path.split('.')[-1].lower()  # Obtain the extension (without .)

    # Supported file types
    supported_extensions = ['txt', 'cpp', 'py', 'md', 'h']  # Add more extensions if needed

    if file_extension == 'pdf' or file_extension in supported_extensions:
        main_window.handle_open_file_path(file_path)
    else:
        QMessageBox.warning(None, "Unsupported File", "File type not supported.")


def _show_context_menu(pos, tree_view, file_model, main_window):
    idx = tree_view.indexAt(pos)
    if not idx.isValid():
        return
    if hasattr(tree_view, "_proxy_model"):
        idx = tree_view._proxy_model.mapToSource(idx)

    path = file_model.filePath(idx)
    is_dir = file_model.isDir(idx)
    target_dir = path if is_dir else os.path.dirname(path)

    menu = QMenu(tree_view)
    act_new_file = menu.addAction("New File")
    act_new_folder = menu.addAction("New Folder")
    menu.addSeparator()
    act_rename = menu.addAction("Rename")
    act_delete = menu.addAction("Delete")
    menu.addSeparator()
    act_reveal = menu.addAction("Reveal in File Explorer")

    chosen = menu.exec_(tree_view.viewport().mapToGlobal(pos))
    if chosen is None:
        return

    def refresh():
        # QFileSystemModel has no refresh() method; force update by re-setting the root path.
        try:
            current_root = file_model.rootPath()
            if current_root:
                file_model.setRootPath("")
                file_model.setRootPath(current_root)
        except Exception:
            pass

    if chosen == act_new_file:
        name, ok = QInputDialog.getText(tree_view, "New File", "File name:")
        if ok and name:
            fp = os.path.join(target_dir, name)
            try:
                os.makedirs(os.path.dirname(fp), exist_ok=True)
                with open(fp, "w", encoding="utf-8"):
                    pass
                refresh()
                if main_window and hasattr(main_window, "handle_open_file_path"):
                    main_window.handle_open_file_path(fp)
            except Exception as e:
                QMessageBox.warning(tree_view, "New File", f"Failed to create file:\n{e}")

    elif chosen == act_new_folder:
        name, ok = QInputDialog.getText(tree_view, "New Folder", "Folder name:")
        if ok and name:
            fp = os.path.join(target_dir, name)
            try:
                os.makedirs(fp, exist_ok=True)
                refresh()
            except Exception as e:
                QMessageBox.warning(tree_view, "New Folder", f"Failed to create folder:\n{e}")

    elif chosen == act_rename:
        base = os.path.basename(path)
        new_name, ok = QInputDialog.getText(tree_view, "Rename", "New name:", text=base)
        if ok and new_name and new_name != base:
            new_path = os.path.join(os.path.dirname(path), new_name)
            try:
                os.rename(path, new_path)
                refresh()
            except Exception as e:
                QMessageBox.warning(tree_view, "Rename", f"Failed to rename:\n{e}")

    elif chosen == act_delete:
        resp = QMessageBox.question(
            tree_view,
            "Delete",
            f"Delete '{os.path.basename(path)}'?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
                refresh()
            except Exception as e:
                QMessageBox.warning(tree_view, "Delete", f"Failed to delete:\n{e}")

    elif chosen == act_reveal:
        try:
            if sys.platform == "win32":
                subprocess.run(["explorer", target_dir], check=False)
            elif sys.platform == "darwin":
                subprocess.run(["open", target_dir], check=False)
            else:
                # Linux and other Unix-like systems
                subprocess.run(["xdg-open", target_dir], check=False)
        except Exception as e:
            logging.exception("Failed to reveal in file explorer: %s", e)