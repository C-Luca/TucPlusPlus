"""
Editor utility functions for the IDE.

This module provides common editor operations like undo, redo,
cut, copy, paste, and zoom.
"""


class EditorUtils:
    """
    Utility functions for editor operations.
    
    All methods are static and operate on an Editor instance.
    
    Usage:
        EditorUtils.undo(editor)
        EditorUtils.copy(editor)
        EditorUtils.zoom_in(editor)
    """
    
    @staticmethod
    def undo(editor):
        """Undo the last edit operation."""
        editor.text_edit.undo()
    
    @staticmethod
    def redo(editor):
        """Redo the last undone operation."""
        editor.text_edit.redo()
    
    @staticmethod
    def cut(editor):
        """Cut selected text to clipboard."""
        editor.text_edit.cut()
    
    @staticmethod
    def copy(editor):
        """Copy selected text to clipboard."""
        editor.text_edit.copy()
    
    @staticmethod
    def paste(editor):
        """Paste text from clipboard."""
        editor.text_edit.paste()
    
    @staticmethod
    def select_all(editor):
        """Select all text in the editor."""
        editor.text_edit.selectAll()
    
    @staticmethod
    def zoom_in(editor):
        """Increase the editor font size."""
        editor.text_edit.zoomIn(2)
    
    @staticmethod
    def zoom_out(editor):
        """Decrease the editor font size."""
        editor.text_edit.zoomOut(2)
    
    @staticmethod
    def get_selected_text(editor) -> str:
        """
        Get the currently selected text.
        
        Returns:
            The selected text, or empty string if no selection
        """
        cursor = editor.text_edit.textCursor()
        return cursor.selectedText()
    
    @staticmethod
    def get_current_line(editor) -> int:
        """
        Get the current line number (1-based).
        
        Returns:
            The current line number
        """
        cursor = editor.text_edit.textCursor()
        return cursor.blockNumber() + 1
    
    @staticmethod
    def get_current_column(editor) -> int:
        """
        Get the current column number (1-based).
        
        Returns:
            The current column number
        """
        cursor = editor.text_edit.textCursor()
        return cursor.columnNumber() + 1
    
    @staticmethod
    def move_cursor_to(editor, line: int, column: int = 1):
        """
        Move the cursor to a specific position.
        
        Args:
            editor: The editor instance
            line: Target line (1-based)
            column: Target column (1-based)
        """
        if hasattr(editor.text_edit, 'move_cursor_to'):
            editor.text_edit.move_cursor_to(line, column)
        else:
            # Fallback implementation
            from PyQt5.QtGui import QTextCursor
            cursor = editor.text_edit.textCursor()
            cursor.movePosition(QTextCursor.Start)
            for _ in range(line - 1):
                cursor.movePosition(QTextCursor.NextBlock)
            for _ in range(column - 1):
                cursor.movePosition(QTextCursor.NextCharacter)
            editor.text_edit.setTextCursor(cursor)


# Alias for backward compatibility with existing code
Utility_Functions = EditorUtils
