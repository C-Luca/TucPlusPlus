"""
Menu building utilities for the IDE.

This module provides helper functions and classes for creating menus
with consistent styling across the application.
"""

import logging
from PyQt5 import QtWidgets
from App.Styles.window_styles import MENU_STYLE


class MenuBuilder:
    """
    Helper class for building styled menus.
    
    Usage:
        builder = MenuBuilder(parent_widget)
        menu = builder.create_menu("Edit")
        menu = builder.add_action(menu, "Undo", callback)
        menu = builder.add_separator(menu)
        menu = builder.add_action(menu, "Cut", callback)
    """
    
    def __init__(self, parent=None, style=None):
        """
        Initialize the MenuBuilder.
        
        Args:
            parent: Parent widget for menus
            style: Custom QSS style string (defaults to MENU_STYLE)
        """
        self.parent = parent
        self.style = style or MENU_STYLE
    
    def create_menu(self, title: str = "") -> QtWidgets.QMenu:
        """Create a new styled menu."""
        menu = QtWidgets.QMenu(title, self.parent)
        menu.setStyleSheet(self.style)
        return menu
    
    def add_action(self, menu: QtWidgets.QMenu, text: str, callback=None, 
                   shortcut: str = None, enabled: bool = True) -> QtWidgets.QAction:
        """
        Add an action to a menu.
        
        Args:
            menu: The menu to add the action to
            text: Display text for the action
            callback: Function to call when action is triggered
            shortcut: Optional keyboard shortcut
            enabled: Whether the action is enabled
            
        Returns:
            The created QAction
        """
        if callback:
            action = menu.addAction(text, callback)
        else:
            action = menu.addAction(text)
        
        if shortcut:
            action.setShortcut(shortcut)
        action.setEnabled(enabled)
        return action
    
    def add_separator(self, menu: QtWidgets.QMenu):
        """Add a separator to the menu."""
        menu.addSeparator()
    
    def add_submenu(self, parent_menu: QtWidgets.QMenu, title: str) -> QtWidgets.QMenu:
        """
        Add a styled submenu to a parent menu.
        
        Args:
            parent_menu: The parent menu
            title: Title for the submenu
            
        Returns:
            The created submenu
        """
        submenu = QtWidgets.QMenu(title, parent_menu)
        submenu.setStyleSheet(self.style)
        parent_menu.addMenu(submenu)
        return submenu


def create_file_menu(parent, actions: dict) -> QtWidgets.QMenu:
    """
    Create a standard File menu with common actions.
    
    Args:
        parent: Parent widget
        actions: Dictionary mapping action names to callbacks
                 Expected keys: 'new', 'open', 'save', 'save_as', 'open_folder'
    
    Returns:
        Configured File menu
    """
    builder = MenuBuilder(parent)
    menu = builder.create_menu("File")
    
    if 'new' in actions:
        builder.add_action(menu, "New File", actions['new'], "Ctrl+N")
    if 'open' in actions:
        builder.add_action(menu, "Open File", actions['open'], "Ctrl+O")
    if 'save' in actions:
        builder.add_action(menu, "Save", actions['save'], "Ctrl+S")
    if 'save_as' in actions:
        builder.add_action(menu, "Save As", actions['save_as'], "Ctrl+Shift+S")
    
    if 'open_folder' in actions:
        builder.add_separator(menu)
        builder.add_action(menu, "Open Folder", actions['open_folder'], "Ctrl+K")
    
    return menu


def create_edit_menu(parent, actions: dict) -> QtWidgets.QMenu:
    """
    Create a standard Edit menu with common actions.
    
    Args:
        parent: Parent widget
        actions: Dictionary mapping action names to callbacks
                 Expected keys: 'undo', 'redo', 'cut', 'copy', 'paste', 'select_all'
    
    Returns:
        Configured Edit menu
    """
    builder = MenuBuilder(parent)
    menu = builder.create_menu("Edit")
    
    if 'undo' in actions:
        builder.add_action(menu, "Undo", actions['undo'], "Ctrl+Z")
    if 'redo' in actions:
        builder.add_action(menu, "Redo", actions['redo'], "Ctrl+Y")
    
    builder.add_separator(menu)
    
    if 'cut' in actions:
        builder.add_action(menu, "Cut", actions['cut'], "Ctrl+X")
    if 'copy' in actions:
        builder.add_action(menu, "Copy", actions['copy'], "Ctrl+C")
    if 'paste' in actions:
        builder.add_action(menu, "Paste", actions['paste'], "Ctrl+V")
    
    builder.add_separator(menu)
    
    if 'select_all' in actions:
        builder.add_action(menu, "Select All", actions['select_all'], "Ctrl+A")
    
    return menu


def create_algorithms_menu(parent, main_window) -> QtWidgets.QMenu:
    """
    Create the algorithms/templates submenu.
    
    This creates the algorithm templates menu that was previously in
    add_algorithms_menu() in window.py.
    
    Args:
        parent: Parent widget
        main_window: Main window for action parent
    
    Returns:
        Configured Algorithms menu with submenus
    """
    builder = MenuBuilder(parent)
    menu = builder.create_menu("Algorithms")
    
    # Sorting algorithms
    sorting = builder.add_submenu(menu, "Sorting")
    sorting.addAction(QtWidgets.QAction("Bubble Sort", main_window))
    sorting.addAction(QtWidgets.QAction("Insertion Sort", main_window))
    sorting.addAction(QtWidgets.QAction("Quick Sort", main_window))
    sorting.addAction(QtWidgets.QAction("Merge Sort", main_window))
    
    # Searching algorithms
    searching = builder.add_submenu(menu, "Searching")
    searching.addAction(QtWidgets.QAction("Binary Search", main_window))
    searching.addAction(QtWidgets.QAction("Linear Search", main_window))
    
    # Data structures
    data_structures = builder.add_submenu(menu, "Data Structures")
    data_structures.addAction(QtWidgets.QAction("Linked List", main_window))
    data_structures.addAction(QtWidgets.QAction("Stack", main_window))
    data_structures.addAction(QtWidgets.QAction("Queue", main_window))
    
    # Graph algorithms
    graph = builder.add_submenu(menu, "Graph Algorithms")
    graph.addAction(QtWidgets.QAction("BFS", main_window))
    graph.addAction(QtWidgets.QAction("DFS", main_window))
    
    # Dynamic programming
    dp = builder.add_submenu(menu, "Dynamic Programming")
    dp.addAction(QtWidgets.QAction("Fibonacci", main_window))
    dp.addAction(QtWidgets.QAction("Knapsack", main_window))
    
    # Shortest path
    shortest = builder.add_submenu(menu, "Shortest Path")
    shortest.addAction(QtWidgets.QAction("Dijkstra", main_window))
    shortest.addAction(QtWidgets.QAction("Floyd-Warshall", main_window))
    shortest.addAction(QtWidgets.QAction("Bellman-Ford", main_window))
    
    # Other
    other = builder.add_submenu(menu, "Other")
    other.addAction(QtWidgets.QAction("Prime Check", main_window))
    other.addAction(QtWidgets.QAction("GCD", main_window))
    
    return menu


def create_themes_menu(parent, themes: list, apply_callback) -> QtWidgets.QMenu:
    """
    Create a themes submenu.
    
    Args:
        parent: Parent widget
        themes: List of theme names
        apply_callback: Callback function(theme_name) to apply a theme
    
    Returns:
        Configured Themes menu
    """
    builder = MenuBuilder(parent)
    menu = builder.create_menu("Themes")
    
    if not themes:
        action = QtWidgets.QAction("No themes available", parent)
        action.setEnabled(False)
        menu.addAction(action)
    else:
        for theme_name in themes:
            display_name = theme_name.replace('_', ' ').title()
            action = QtWidgets.QAction(display_name, parent)
            # Use default argument to capture theme_name correctly in lambda
            action.triggered.connect(lambda checked, tn=theme_name: apply_callback(tn))
            menu.addAction(action)
    
    return menu
