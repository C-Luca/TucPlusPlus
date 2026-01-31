


class EditorUtils:

    
    @staticmethod
    def undo(editor):
        editor.text_edit.undo()
    
    @staticmethod
    def redo(editor):
        editor.text_edit.redo()
    
    @staticmethod
    def cut(editor):
        editor.text_edit.cut()
    
    @staticmethod
    def copy(editor):
        editor.text_edit.copy()
    
    @staticmethod
    def paste(editor):
        editor.text_edit.paste()
    
    @staticmethod
    def select_all(editor):
        editor.text_edit.selectAll()
    
    @staticmethod
    def zoom_in(editor):
        editor.text_edit.zoomIn(2)
    
    @staticmethod
    def zoom_out(editor):
        editor.text_edit.zoomOut(2)
    
    @staticmethod
    def get_selected_text(editor) -> str:
        cursor = editor.text_edit.textCursor()
        return cursor.selectedText()
    
    @staticmethod
    def get_current_line(editor) -> int:
        cursor = editor.text_edit.textCursor()
        return cursor.blockNumber() + 1
    
    @staticmethod
    def get_current_column(editor) -> int:
        cursor = editor.text_edit.textCursor()
        return cursor.columnNumber() + 1
    
    @staticmethod
    def move_cursor_to(editor, line: int, column: int = 1):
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
