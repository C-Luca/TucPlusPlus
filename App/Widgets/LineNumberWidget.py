from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QRect, QSize
from PyQt5.QtGui import QPainter, QColor, QFont, QFontMetrics


ALIGN_RIGHT = 0x0002
ALIGN_VCENTER = 0x0080


class LineNumberWidget(QWidget):

    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

        self.background_color = QColor("#1e2227")
        self.text_color = QColor("#6b7280")
        self.current_line_color = QColor("#78A083")
        self.border_color = QColor("#2d333b")

        self.editor.blockCountChanged.connect(self.update_width)
        self.editor.updateRequest.connect(self.update_area)
        self.editor.cursorPositionChanged.connect(self.highlight_current_line)

        self.update_width()

    def update_width(self):
        """Space for line numbers + arrow."""
        digits = max(3, len(str(max(1, self.editor.blockCount()))))

        font = QFont(self.editor.font())
        font.setPointSize(max(8, self.editor.font().pointSize() - 2))

        fm = QFontMetrics(font)
        width = fm.horizontalAdvance('9') * digits + 22  # 10px for arrow

        if self.width() != width:
            self.setFixedWidth(width)

    def update_area(self, rect, dy):
        if dy:
            self.scroll(0, dy)
        else:
            self.update(0, rect.y(), self.width(), rect.height())

        if rect.contains(self.editor.viewport().rect()):
            self.update_width()

    def highlight_current_line(self):
        self.update()

    def sizeHint(self):
        return QSize(self.width(), 0)
    def get_line_from_y(self, y):
        """Return 1-based line number for a y coordinate inside the widget."""
        block = self.editor.firstVisibleBlock()
        block_number = block.blockNumber()

        top = int(self.editor.blockBoundingGeometry(block)
                  .translated(self.editor.contentOffset()).top())
        bottom = top + int(self.editor.blockBoundingRect(block).height())

        while block.isValid():
            if top <= y <= bottom:
                return block_number + 1
            block = block.next()
            top = bottom
            bottom = top + int(self.editor.blockBoundingRect(block).height())
            block_number += 1
        return None
    
    def paintEvent(self, event):
        painter = QPainter(self)
        editor = self.editor

        painter.fillRect(event.rect(), self.background_color)

        # Vertical border line
        painter.setPen(self.border_color)
        painter.drawLine(self.width() - 1, event.rect().top(),
                         self.width() - 1, event.rect().bottom())

        block = editor.firstVisibleBlock()
        block_number = block.blockNumber()

        top = int(editor.blockBoundingGeometry(block)
                  .translated(editor.contentOffset()).top())
        bottom = top + int(editor.blockBoundingRect(block).height())

        # Current cursor line
        current_line = editor.textCursor().blockNumber()

        # Fold metadata (from Editor)
        fold_starts = getattr(editor, "fold_starts", {})
        fold_states = getattr(editor, "fold_states", {})

        fold_starts = [2,5,10]
        fold_states = {2: False, 5: True, 10: False}    

        # Use smaller font for line numbers
        font = QFont(editor.font())
        font.setPointSize(max(8, editor.font().pointSize() - 2))
        painter.setFont(font)

        line_fm = QFontMetrics(font)

        while block.isValid() and top <= event.rect().bottom():

            if block.isVisible() and bottom >= event.rect().top():
                line_number = block_number + 1

                # Highlight for current line
                if block_number == current_line:
                    bold = QFont(font)
                    bold.setBold(True)
                    painter.setFont(bold)
                    painter.setPen(self.current_line_color)
                else:
                    painter.setFont(font)
                    painter.setPen(self.text_color)

                # Line number rectangle
                num_rect = QRect(0, top,
                                 self.width() - 14,
                                 line_fm.height())

                painter.drawText(num_rect,
                                 ALIGN_RIGHT | ALIGN_VCENTER,
                                 str(line_number))

                # Draw arrow if fold starts here
                if line_number in fold_starts:
                    arrow_rect = QRect(self.width() - 14,
                                       top + (line_fm.height() // 4),
                                       12,
                                       12)

                    is_folded = fold_states.get(line_number, False)
                    arrow = "▶" if is_folded else "▼"

                    # painter.drawText(arrow_rect, arrow)
                    painter.setPen(self.text_color)
                    painter.drawText(arrow_rect, Qt.AlignCenter, arrow)

            block = block.next()
            top = bottom
            bottom = top + int(editor.blockBoundingRect(block).height())
            block_number += 1

        painter.end()
