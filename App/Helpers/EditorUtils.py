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
            
        Raises:
            ValueError: If line < 1 or column < 1
        """
        # Input validation
        if line < 1:
            raise ValueError(f"line must be >= 1, got {line}")
        if column < 1:
            raise ValueError(f"column must be >= 1, got {column}")
        
        if hasattr(editor.text_edit, 'move_cursor_to'):
            editor.text_edit.move_cursor_to(line, column)
        else:
            # Fallback implementation using findBlockByNumber for O(1) lookup
            from PyQt5.QtGui import QTextCursor
            
            document = editor.text_edit.document()
            block = document.findBlockByNumber(line - 1)  # 0-based block number
            
            if not block.isValid():
                # Line is beyond document end - go to last block
                block = document.lastBlock()
            
            # Calculate position: block start + clamped column offset
            block_length = block.length() - 1  # -1 for block separator
            clamped_column = min(column - 1, max(0, block_length))
            position = block.position() + clamped_column
            
            # Clamp to document length
            position = min(position, document.characterCount() - 1)
            
            cursor = editor.text_edit.textCursor()
            cursor.setPosition(position)
            editor.text_edit.setTextCursor(cursor)


# Alias for backward compatibility with existing code
Utility_Functions = EditorUtils
