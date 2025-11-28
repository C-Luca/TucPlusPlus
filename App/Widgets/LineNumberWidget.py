from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QRect, QSize
from PyQt5.QtGui import QPainter, QColor, QFont, QTextFormat

# Alignment flags - use 0x0002 for AlignRight and 0x0080 for AlignVCenter
# These are the actual Qt flag values
ALIGN_RIGHT = 0x0002
ALIGN_VCENTER = 0x0080


class LineNumberWidget(QWidget):
    """
    A widget that displays line numbers alongside a QPlainTextEdit editor.
    """
    
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor
        self.setObjectName("LineNumberWidget")
        
        # Style settings
        self.background_color = QColor("#1e2227")
        self.text_color = QColor("#6b7280")
        self.current_line_color = QColor("#78A083")
        self.border_color = QColor("#2d333b")
        
        # Connect signals to update line numbers
        self.editor.blockCountChanged.connect(self.update_width)
        self.editor.updateRequest.connect(self.update_area)
        self.editor.cursorPositionChanged.connect(self.highlight_current_line)
        
        self.update_width()
        
    def update_width(self):
        """Calculate and set the width needed to display all line numbers."""
        digits = len(str(max(1, self.editor.blockCount())))
        # Minimum 3 digits width, plus padding
        digits = max(3, digits)
        
        # Use a smaller font for line numbers
        font = QFont(self.editor.font())
        font.setPointSize(max(8, self.editor.font().pointSize() - 2))  # 2pt smaller than editor
        from PyQt5.QtGui import QFontMetrics
        font_metrics = QFontMetrics(font)
        width = font_metrics.horizontalAdvance('9') * digits + 24  # increased padding
        
        if self.width() != width:
            self.setFixedWidth(width)
            
    def update_area(self, rect, dy):
        """Update the line number area when the editor viewport scrolls."""
        if dy:
            self.scroll(0, dy)
        else:
            self.update(0, rect.y(), self.width(), rect.height())
            
        if rect.contains(self.editor.viewport().rect()):
            self.update_width()
            
    def highlight_current_line(self):
        """Repaint to highlight the current line number."""
        self.update()
        
    def sizeHint(self):
        return QSize(self.width(), 0)
        
    def paintEvent(self, event):
        """Paint the line numbers."""
        painter = QPainter(self)
        
        # Fill background
        painter.fillRect(event.rect(), self.background_color)
        
        # Draw right border
        painter.setPen(self.border_color)
        painter.drawLine(self.width() - 1, event.rect().top(), 
                        self.width() - 1, event.rect().bottom())
        
        # Get the first visible block
        block = self.editor.firstVisibleBlock()
        block_number = block.blockNumber()
        
        # Get the top position of the first visible block
        top = int(self.editor.blockBoundingGeometry(block).translated(
            self.editor.contentOffset()).top())
        bottom = top + int(self.editor.blockBoundingRect(block).height())
        
        # Get current line number for highlighting
        current_block = self.editor.textCursor().blockNumber()
        
        # Set font - use smaller font for line numbers
        font = QFont(self.editor.font())
        font.setPointSize(max(8, self.editor.font().pointSize() - 2))  # 2pt smaller than editor
        painter.setFont(font)
        
        # Get font metrics for the smaller font
        from PyQt5.QtGui import QFontMetrics
        line_font_metrics = QFontMetrics(font)
        
        # Paint line numbers for visible blocks
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                
                # Highlight current line number
                if block_number == current_block:
                    painter.setPen(self.current_line_color)
                    bold_font = QFont(font)
                    bold_font.setBold(True)
                    painter.setFont(bold_font)
                else:
                    painter.setPen(self.text_color)
                    painter.setFont(font)
                
                # Draw the line number right-aligned with padding
                # Center vertically within the line height
                line_height = self.editor.fontMetrics().height()
                y_offset = (line_height - line_font_metrics.height()) // 2
                painter.drawText(0, top + y_offset, self.width() - 10, 
                               line_font_metrics.height(),
                               ALIGN_RIGHT | ALIGN_VCENTER, number)
            
            block = block.next()
            top = bottom
            bottom = top + int(self.editor.blockBoundingRect(block).height())
            block_number += 1
            
        painter.end()
        
    def set_colors(self, background=None, text=None, current_line=None, border=None):
        """Update the colors used for painting."""
        if background:
            self.background_color = QColor(background)
        if text:
            self.text_color = QColor(text)
        if current_line:
            self.current_line_color = QColor(current_line)
        if border:
            self.border_color = QColor(border)
        self.update()
