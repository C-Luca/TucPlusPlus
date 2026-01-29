"""
Comment handling utilities for the IDE.

This module provides functions for commenting and uncommenting
lines in the code editor.
"""

from PyQt5 import QtGui
from PyQt5.QtGui import QTextCursor


def comment_line_or_selection(ui):
    """
    Toggle comments on the current line or selection.
    
    If nothing is selected, comments/uncomments the current line.
    If text is selected, comments/uncomments all lines in the selection.
    Lines that are already commented (start with //) will be uncommented.
    
    Args:
        ui: The main UI instance with plainTextEdit attribute
    """
    editor = ui.plainTextEdit.text_edit
    cursor = editor.textCursor()
    
    if not cursor.hasSelection():
        # No selection - work on current line
        cursor.select(QtGui.QTextCursor.LineUnderCursor)
        lines = [cursor.selectedText()]
    else:
        # Selection exists - work on all lines in selection
        start_selection = cursor.selectionStart()
        end_selection = cursor.selectionEnd()
        
        start_cursor = QTextCursor(editor.document())
        start_cursor.setPosition(start_selection)
        start_cursor.movePosition(QtGui.QTextCursor.StartOfBlock)
        
        end_cursor = QTextCursor(editor.document())
        end_cursor.setPosition(end_selection)
        end_cursor.movePosition(QtGui.QTextCursor.EndOfBlock)
        
        cursor.setPosition(start_cursor.position())
        cursor.setPosition(end_cursor.position(), QtGui.QTextCursor.KeepAnchor)
        lines = cursor.selectedText().split('\u2029')  # Unicode paragraph separator
    
    # Check if all lines are already commented
    if all(line.strip().startswith("//") for line in lines):
        # Uncomment
        new_lines = [line.replace("//", "", 1) for line in lines]
    else:
        # Comment
        new_lines = ["//" + line for line in lines]
    
    cursor.insertText("\n".join(new_lines))
    editor.setTextCursor(cursor)


def toggle_block_comment(ui):
    """
    Toggle a block comment (/* ... */) around the selection.
    
    Args:
        ui: The main UI instance with plainTextEdit attribute
    """
    editor = ui.plainTextEdit.text_edit
    cursor = editor.textCursor()
    
    if not cursor.hasSelection():
        return
    
    selected_text = cursor.selectedText()
    
    # Check if already block commented
    stripped = selected_text.strip()
    if stripped.startswith("/*") and stripped.endswith("*/"):
        # Remove block comment
        new_text = stripped[2:-2].strip()
    else:
        # Add block comment
        new_text = f"/* {selected_text} */"
    
    cursor.insertText(new_text)
    editor.setTextCursor(cursor)
