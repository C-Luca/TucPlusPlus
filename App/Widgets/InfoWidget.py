from PyQt5.QtWidgets import  QWidget, QVBoxLayout, QHBoxLayout, QToolButton, QSizePolicy
from PyQt5.QtWidgets import QTreeWidget, QTreeWidgetItem, QHeaderView
from PyQt5.QtWidgets import QTreeWidget, QTreeWidgetItem, QHeaderView
from PyQt5.QtCore import Qt

class SymbolTree(QTreeWidget):
    def __init__(self, editor = None):
        super().__init__()
        
        self.setColumnCount(2)
        self.setHeaderLabels(["Symbol", "Type"])
        self.setHeaderHidden(True) 
        
        self.setIndentation(15)      
        self.setUniformRowHeights(True) #
        
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        
        header = self.header()
        self.editor = editor
       
       
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents) 
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setStretchLastSection(False)

       
        self.setStyleSheet("""
            QTreeWidget {
                border: none;
                background-color: #2b2b2b;
                color: #dcdcdc;
            }
            QTreeWidget::item {
                padding-top: 2px;
                padding-bottom: 2px;
                padding-left: 4px;
                padding-right: 10px;
            }
        """)

        self.itemExpanded.connect(self.adjust_tree_width)
        self.itemCollapsed.connect(self.adjust_tree_width)

        self.itemClicked.connect(self.on_item_clicked)

    def add_top_level(self, name, symbol_type, line = None, column = None):
        item = QTreeWidgetItem(self)
        item.setText(0, name)
        item.setText(1, symbol_type)
        item.setTextAlignment(1, Qt.AlignRight)
        
        item.setData(0, Qt.UserRole, {"line": line, "column": column})

        self.adjust_tree_width() 
        return item

    def add_child(self, parent_item, name, symbol_type, line=None, column = None):
        item = QTreeWidgetItem(parent_item)
        item.setText(0, name)
        item.setText(1, symbol_type)
        item.setTextAlignment(1, Qt.AlignRight)

        item.setData(0, Qt.UserRole, {"line": line, "column": column})

        self.adjust_tree_width() 
        return item

    def clear_symbols(self):
        self.clear()
        self.adjust_tree_width()

    def adjust_tree_width(self):
        self.header().resizeSections(QHeaderView.ResizeToContents)
        
        total_width = 0
        for i in range(self.columnCount()):
            total_width += self.columnWidth(i)
        total_width += 25 

    def add_symbol(self, parent_item, symbol):
        name = symbol.get("name", "")
        detail = symbol.get("detail", "")
        line = symbol.get("line", "")
        column = symbol.get("column", "")
        if parent_item is None:
            item = self.add_top_level(name, detail, line, column)
        else:
            item = self.add_child(parent_item, name, detail, line, column)
        item.setExpanded(True)

        for child in symbol.get("children", []):
            self.add_symbol(item, child)
            
    def from_ast_parser(self, parserResult):
        self.clear_symbols()
        for symbol in parserResult:
            self.add_symbol(None, symbol)

    def on_item_clicked(self, item, column):
        data = item.data(0, Qt.UserRole)
        line = data.get("line")
        column = data.get("column")
        if line != "" and column != "":
            self.editor.text_edit.move_cursor_to(line+1, column)


class VerticalCollapsibleWidget(QWidget):

    def __init__(self, content_widget=None, editor = None):
        super().__init__()
        self.editor = editor
        self.header_widget = QWidget()
        self.header_layout = QHBoxLayout(self.header_widget)
        self.header_layout.setContentsMargins(0, 0, 0, 0)
        self.header_layout.setSpacing(2) 

        self.toggle_btn = QToolButton(checkable=True, checked=False)
        self.toggle_btn.setArrowType(Qt.DownArrow)

        self.toggle_btn.clicked.connect(self.toggle)
        self.toggle_btn.setStyleSheet("border: none;")

        self.refresh_btn = QToolButton()
        self.refresh_btn.setText("↻") 
        self.refresh_btn.setToolTip("Refresh Symbols")
        self.refresh_btn.clicked.connect(self.refreshInfo)
        self.refresh_btn.setStyleSheet("border: none; font-weight: bold;")

        self.header_layout.addWidget(self.toggle_btn)
        self.header_layout.addWidget(self.refresh_btn)
        self.header_layout.addStretch()

        self.content = QWidget()
        self.content.setVisible(True)
        
        # self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        # self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        # self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.content_widget = content_widget
        self.setup_content_widget()
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.layout.setAlignment(Qt.AlignTop) 

        self.apply_style()

        self.layout.addWidget(self.header_widget)
        self.layout.addWidget(self.content)

    def setup_content_widget(self):
        if self.content_widget:
            content_layout = QVBoxLayout(self.content)
            content_layout.setContentsMargins(0, 0, 0, 0)
            content_layout.setSpacing(0)
            content_layout.addWidget(self.content_widget)
            
    def apply_style(self):
        bg = getattr(self, "background_color", "#23272b")
        fg = getattr(self, "font_color", "#ffffff")
        
        style = f"""
            QWidget {{ background-color: {bg}; color: {fg}; }}
            QToolButton {{ color: {fg}; padding: 2px; }}
            QToolButton:hover {{ background-color: #3a3a3a; border-radius: 3px; }}
        """
        self.setStyleSheet(style)

    def toggle(self, checked):
        self.content.setVisible(checked)
        self.toggle_btn.setArrowType(
            Qt.DownArrow if checked else Qt.RightArrow
        )

    def refreshInfo(self, checked = False):
        self.editor.get_document_symbol_request()
        print("Refreshed Info")
