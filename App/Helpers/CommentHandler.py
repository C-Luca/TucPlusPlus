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
    
    # Use Qt paragraph separator for consistency
    separator = '\u2029'
    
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
        lines = cursor.selectedText().split(separator)  # Unicode paragraph separator
    
    # Check if all non-empty lines are already commented (treat blank lines as OK)
    if all(line.strip() == "" or line.lstrip().startswith("//") for line in lines):
        # Uncomment - only strip '//' from lines that actually have it
        new_lines = []
        for line in lines:
            if line.lstrip().startswith("//"):
                # Find the position of '//' and remove it, preserving indentation
                idx = line.find("//")
                new_lines.append(line[:idx] + line[idx+2:])
            else:
                # Blank or non-comment line - preserve as is
                new_lines.append(line)
    else:
        # Comment
        new_lines = ["//" + line for line in lines]
    
    cursor.insertText(separator.join(new_lines))
    editor.setTextCursor(cursor)


def toggle_block_comment(ui):
    """
    Toggle a block comment (/* ... */) around the selection.
    
    Args:
        ui: The main UI instance with plainTextEdit attribute
    """
    import re
    
    editor = ui.plainTextEdit.text_edit
    cursor = editor.textCursor()
    
    if not cursor.hasSelection():
        return
    
    selected_text = cursor.selectedText()
    
    # Check if already block commented using a stricter match:
    # The entire selection must be exactly one block comment (anchored regex)
    stripped = selected_text.strip()
    
    # Use anchored regex to ensure entire selection is a single block comment
    # Match: starts with /*, ends with */, and no other /* or */ inside
    block_comment_pattern = re.compile(r'^\s*/\*[\s\S]*\*/\s*$')
    
    if block_comment_pattern.match(selected_text):
        # Check for nested block comments using the trimmed version
        inner_content = stripped[2:-2]  # Content between /* and */ (from stripped, for nested check only)
        if '/*' in inner_content or '*/' in inner_content:
            # Nested block comments detected - leave selection unchanged to avoid double-wrapping
            new_text = selected_text
        else:
            # Remove block comment - preserve inner whitespace by extracting from original selected_text
            # (not from stripped, so leading/trailing whitespace inside the comment is kept)
            start_idx = selected_text.find('/*')
            end_idx = selected_text.rfind('*/')
            new_text = selected_text[start_idx + 2:end_idx]
    else:
        # Add block comment
        new_text = f"/* {selected_text} */"
    
    cursor.insertText(new_text)
    editor.setTextCursor(cursor)
