

import logging
from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt
from App.Styles.window_styles import TOOLBAR_BUTTON_STYLE, TOOLBAR_PRIMARY_BUTTON_STYLE
from App.Styles.colors import Colors


class ToolbarBuilder:

    def __init__(self, button_style=None, primary_style=None):

        self.button_style = button_style or TOOLBAR_BUTTON_STYLE
        self.primary_style = primary_style or TOOLBAR_PRIMARY_BUTTON_STYLE
    
    def create_toolbar(self, height: int = 48) -> QtWidgets.QWidget:

        toolbar = QtWidgets.QWidget()
        toolbar.setObjectName("main_toolbar")
        toolbar.setFixedHeight(height)
        toolbar.setStyleSheet(f"background: {Colors.BACKGROUND_MAIN}; border-bottom: 1px solid {Colors.BACKGROUND_DARK};")
        
        layout = QtWidgets.QHBoxLayout(toolbar)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(8)
        
        return toolbar
    
    def get_layout(self, toolbar: QtWidgets.QWidget) -> QtWidgets.QHBoxLayout:
        return toolbar.layout()
    
    def add_button(self, toolbar: QtWidgets.QWidget, text: str, 
                   callback=None, icon=None, tooltip: str = None) -> QtWidgets.QPushButton:
        button = QtWidgets.QPushButton(text)
        button.setStyleSheet(self.button_style)
        button.setCursor(Qt.PointingHandCursor)
        
        if icon:
            button.setIcon(icon)
        if tooltip:
            button.setToolTip(tooltip)
        if callback:
            button.clicked.connect(callback)
        
        toolbar.layout().addWidget(button)
        return button
    
    def add_primary_button(self, toolbar: QtWidgets.QWidget, text: str,
                           callback=None, icon=None, tooltip: str = None) -> QtWidgets.QPushButton:
        button = QtWidgets.QPushButton(text)
        button.setStyleSheet(self.primary_style)
        button.setCursor(Qt.PointingHandCursor)
        
        if icon:
            button.setIcon(icon)
        if tooltip:
            button.setToolTip(tooltip)
        if callback:
            button.clicked.connect(callback)
        
        toolbar.layout().addWidget(button)
        return button
    
    def add_spacing(self, toolbar: QtWidgets.QWidget, width: int = 8):
        toolbar.layout().addSpacing(width)
    
    def add_stretch(self, toolbar: QtWidgets.QWidget):
        toolbar.layout().addStretch()
    
    def add_label(self, toolbar: QtWidgets.QWidget, text: str,
                  color: str = None) -> QtWidgets.QLabel:
        label = QtWidgets.QLabel(text)
        color = color or Colors.TEXT_SECONDARY
        label.setStyleSheet(f"color: {color}; padding-left: 4px; padding-right: 4px;")
        toolbar.layout().addWidget(label)
        return label


def create_main_toolbar(ui) -> QtWidgets.QWidget:
    builder = ToolbarBuilder()
    toolbar = builder.create_toolbar(48)
    
    # Pre-initialize all toolbar attributes to None so callers can detect
    # incomplete construction instead of getting AttributeError
    toolbar.btn_new = None
    toolbar.btn_open_folder = None
    toolbar.btn_save = None
    toolbar.run_button = None
    toolbar.stop_button = None
    toolbar.run_status_label = None
    toolbar.btn_format = None
    toolbar.btn_assistant = None
    
    try:
        st = QtWidgets.QApplication.style()
        
        # File operations
        btn_new = builder.add_button(toolbar, "New")
        btn_new.setIcon(st.standardIcon(QtWidgets.QStyle.SP_FileIcon))
        
        btn_open_folder = builder.add_button(toolbar, "Open Folder")
        btn_open_folder.setIcon(st.standardIcon(QtWidgets.QStyle.SP_DirOpenIcon))
        
        btn_save = builder.add_button(toolbar, "Save")
        btn_save.setIcon(st.standardIcon(QtWidgets.QStyle.SP_DialogSaveButton))
        
        builder.add_spacing(toolbar)
        
        # Run is primary
        run_button = builder.add_primary_button(toolbar, "Run")
        run_button.setIcon(st.standardIcon(QtWidgets.QStyle.SP_MediaPlay))
        
        stop_button = builder.add_button(toolbar, "Stop")
        stop_button.setIcon(st.standardIcon(QtWidgets.QStyle.SP_MediaStop))
        stop_button.setEnabled(False)
        
        status_label = builder.add_label(toolbar, "Ready")
        
        builder.add_stretch(toolbar)
        
        btn_format = builder.add_button(toolbar, "Format")
        btn_format.setIcon(st.standardIcon(QtWidgets.QStyle.SP_BrowserReload))
        
        btn_assistant = builder.add_button(toolbar, "Assistant")
        btn_assistant.setIcon(st.standardIcon(QtWidgets.QStyle.SP_MessageBoxInformation))
        
        # Store references on the toolbar for later access
        toolbar.btn_new = btn_new
        toolbar.btn_open_folder = btn_open_folder
        toolbar.btn_save = btn_save
        toolbar.run_button = run_button
        toolbar.stop_button = stop_button
        toolbar.run_status_label = status_label
        toolbar.btn_format = btn_format
        toolbar.btn_assistant = btn_assistant
        
    except Exception as e:
        logging.exception("Error creating toolbar: %s", e)
        raise  # Re-raise to surface construction failure to callers
    
    return toolbar
