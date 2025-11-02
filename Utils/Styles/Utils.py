
from Utils.Styles.StyleBuilder import QtStyleBuilder

def get_editor_style():
    """Editor style using QtStyleBuilder"""
    return(QtStyleBuilder()
            .color("white")
            .border("1px", "solid", "#5c5f77")
            .border_radius("5px")
            .padding("5px")
            .build())

def get_main_window_style():
    """Main window style using QtStyleBuilder"""
    return (QtStyleBuilder()
            .background_color("#344955")
            .build("QMainWindow"))

def get_button_style():
    """Function button style using QtStyleBuilder"""
    button_style = (QtStyleBuilder()
                   .color("#000")
                   .background_color("#344955")
                   .border("1px", "solid", "#50727B")
                   .border_radius("10px")
                   .padding("5px 5px")
                   .font_family("'Roboto Mono', 'Roboto', monospace")
                   .font_size("22px")
                   .margin("5px 5px")
                   .build("QPushButton#FunctionButton"))
    
    hover_style = (QtStyleBuilder()
                  .color("#344955")
                  .background_color("#78A083")
                  .border("2px", "solid", "#344955")
                  .build("QPushButton#FunctionButton:hover"))
    
    checked_style = (QtStyleBuilder()
                    .color("#344955")
                    .background_color("#78A083")
                    .border("2px", "solid", "#344955")
                    .build("QPushButton#FunctionButton:checked"))
    
    return button_style + "\n" + hover_style + "\n" + checked_style

def get_grid_layout_style():
    """Grid layout widget style using QtStyleBuilder"""
    return (QtStyleBuilder()
            .background_color("#344955")
            .color("#e0e0e0")
            .build("QWidget"))

def get_placeholder_style():
    """Placeholder style for labels and tree views using QtStyleBuilder"""
    label_style = (QtStyleBuilder()
                  .background_color("#344955")
                  .color("#78A083")
                  .font_family("'Roboto Mono', 'Roboto', monospace")
                  .font_size("14px")
                  .border("1px", "solid", "#50727B")
                  .build("QLabel"))
    
    tree_style = (QtStyleBuilder()
                 .background_color("#23272b")
                 .color("#e0e0e0")
                 .font_family("'Roboto Mono', 'Roboto', monospace")
                 .font_size("14px")
                 .border("1px", "solid", "#50727B")
                 .build("QTreeView"))
    
    return label_style + "\n" + tree_style

def get_menu_style():
    """Menu style using QtStyleBuilder"""
    menu_style = (QtStyleBuilder()
                 .background_color("#344955")
                 .border("2px", "solid", "#78A083")
                 .border_radius("10px")
                 .padding("8px")
                 .min_width("200px")
                 .build("QMenu"))
    
    item_style = (QtStyleBuilder()
                 .background_color("transparent")
                 .color("#78A083")
                 .padding("8px 24px")
                 .border_radius("8px")
                 .min_width("180px")
                 .build("QMenu::item"))
    
    selected_style = (QtStyleBuilder()
                     .background_color("#78A083")
                     .color("#344955")
                     .build("QMenu::item:selected"))
    
    disabled_style = (QtStyleBuilder()
                     .background_color("#78A083")
                     .color("#344955")
                     .font_weight("bold")
                     .build("QMenu::item:disabled"))
    
    return menu_style + "\n" + item_style + "\n" + selected_style + "\n" + disabled_style

def get_menu_button_style():
    """Menu button style using QtStyleBuilder"""
    button_style = (QtStyleBuilder()
                   .background_color("#344955")
                   .color("#78A083")
                   .border("2px", "solid", "#78A083")
                   .border_radius("15px")
                   .padding("8px 8px")
                   .font_size("22px")
                   .min_width("50px")
                   .min_height("20px")
                   .build("QPushButton"))
    
    hover_style = (QtStyleBuilder()
                  .background_color("#78A083")
                  .color("#344955")
                  .border("2px", "solid", "#344955")
                  .build("QPushButton:hover"))
    
    checked_style = (QtStyleBuilder()
                    .background_color("#78A083")
                    .color("#344955")
                    .border("2px", "solid", "#344955")
                    .build("QPushButton:checked"))
    
    # Menu indicator style (hiding the dropdown arrow)
    indicator_style = """
    QPushButton::menu-indicator {
        image: none;
        width: 0px;
        height: 0px;
    }
    """
    
    return button_style + "\n" + hover_style + "\n" + checked_style + "\n" + indicator_style

def get_small_menu_button_style():
    """Small menu button style using QtStyleBuilder"""
    button_style = (QtStyleBuilder()
                   .background_color("#344955")
                   .color("#78A083")
                   .border("2px", "solid", "#78A083")
                   .build("QPushButton"))
    
    hover_style = (QtStyleBuilder()
                  .background_color("#78A083")
                  .color("#344955")
                  .border("2px", "solid", "#344955")
                  .build("QPushButton:hover"))
    
    checked_style = (QtStyleBuilder()
                    .background_color("#78A083")
                    .color("#344955")
                    .border("2px", "solid", "#344955")
                    .build("QPushButton:checked"))
    
    # Menu indicator style (hiding the dropdown arrow)
    indicator_style = """
    QPushButton::menu-indicator {
        image: none;
        width: 0px;
        height: 0px;
    }
    """
    
    return button_style + "\n" + hover_style + "\n" + checked_style + "\n" + indicator_style

def get_standard_button_style():
    """Standard button style using QtStyleBuilder"""
    return (QtStyleBuilder()
            .background_color("#5c5f77")
            .color("#ffffff")
            .border("1px", "solid", "#35374b")
            .border_radius("5px")
            .padding("5px")
            .hover_state(**{
                'background-color': '#6d6f8a',
                'border': '1px solid #ffffff'
            })
            .build("QPushButton"))

def get_terminal_style():
    """Terminal style using QtStyleBuilder"""
    return (QtStyleBuilder()
            .background_color("#181b1f")
            .color("#e0e0e0")
            .font_family("'Roboto Mono', 'Roboto', monospace")
            .font_size("14px")
            .border("1px", "solid", "#344955")
            .border_radius("5px")
            .padding("5px")
            .build("QPlainTextEdit"))

def get_file_tab_style():
    """File tab style using QtStyleBuilder - Complex style needs manual CSS"""
    # Note: This style is complex with subcontrols, so we'll build parts with QtStyleBuilder
    # and combine with manual CSS for subcontrols
    
    pane_style = (QtStyleBuilder()
                 .background_color("#23272b")
                 .border_top("2px", "solid", "#78A083")
                 .margin("0px 0px 0px 10px")
                 .build("QTabWidget::pane"))
    
    # Complex subcontrol styles that can't be easily built with our current builder
    manual_css = """
QTabBar {
    margin-top: 8px;
    qproperty-drawBase: 0;
}

QTabBar::tab {
    background: transparent;
    border: none;
    min-width: 0px;
    min-height: 0px;
    padding: 0px;
    margin: 0px;
}
QTabBar::tab:selected {
    background: transparent;
    border: none;
}
QTabBar::tab:!selected {
    background: transparent;
    border: none;
}
QTabBar::tab:hover {
    background: transparent;
    color: inherit;
    border: none;
}

QTabBar::close-button {
    subcontrol-origin: padding;
    subcontrol-position: right;
    image: url(none);
    background: transparent;
    color: #344955;
    border: none;
    border-radius: 8px;
    width: 18px;
    height: 18px;
    margin-left: 4px;
    margin-right: 2px;
    font-size: 16px;
}

QTabBar::close-button:hover {
    background: #e57373;
    color: #fff;
}
    """
    
    return pane_style + "\n" + manual_css

def get_font_dropdown_style():
    """Font dropdown style using QtStyleBuilder"""
    combo_style = (QtStyleBuilder()
                  .background_color("#282c34")
                  .color("#f8f8f2")
                  .border("1px", "solid", "#44475a")
                  .build("QFontComboBox"))
    
    # Item view style (complex selector, needs manual CSS)
    item_view_css = """
    QFontComboBox QAbstractItemView {
        background-color: #232629;
        color: #f8f8f2;
        selection-background-color: #44475a;
        selection-color: #ffffff;
    }
    """
    
    return combo_style + "\n" + item_view_css

def get_settings_style():
    """Settings dialog style using QtStyleBuilder"""
    dialog_style = (QtStyleBuilder()
                   .background_color("#2e2f3e")
                   .color("#f8f8f2")
                   .build("QDialog"))
    
    label_style = (QtStyleBuilder()
                  .color("#f8f8f2")
                  .build("QLabel"))
    
    input_style = (QtStyleBuilder()
                  .background_color("#2e2f3e")
                  .color("#f8f8f2")
                  .border("1px", "solid", "#44475a")
                  .build("QSpinBox, QFontComboBox, QHBoxLayout, QFontComboBox"))
    
    button_style = (QtStyleBuilder()
                   .background_color("#5c5f77")
                   .color("#ffffff")
                   .border("1px", "solid", "#35374b")
                   .border_radius("5px")
                   .padding("5px")
                   .hover_state(**{
                       'background-color': '#6d6f8a',
                       'border': '1px solid #ffffff'
                   })
                   .build("QPushButton"))
    
    return dialog_style + "\n" + label_style + "\n" + input_style + "\n" + button_style

def get_completion_popup_style():
    """Completion popup style using QtStyleBuilder"""
    list_style = (QtStyleBuilder()
                 .background_color("#23272e")
                 .color("#e6e6e6")
                 .border("1px", "solid", "#444")
                 .border_radius("6px")
                 .font_size("14px")
                 .padding("4px 0")
                 .build("QListWidget"))
    
    item_style = (QtStyleBuilder()
                 .padding("6px 16px")
                 .border("none")
                 .build("QListWidget::item"))
    
    selected_style = (QtStyleBuilder()
                     .background_color("#3d4250")
                     .color("#ffffff")
                     .build("QListWidget::item:selected"))
    
    hover_style = (QtStyleBuilder()
                  .background_color("#2a2f3a")
                  .color("#ffffff")
                  .build("QListWidget::item:hover"))
    
    # Add selection background color manually (complex property)
    manual_css = """
    QListWidget {
        selection-background-color: #3d4250;
        selection-color: #ffffff;
    }
    """
    
    return list_style + "\n" + item_style + "\n" + selected_style + "\n" + hover_style + "\n" + manual_css

get_editor_style()





# Assign uppercase constants to their corresponding builder functions
EDITOR_STYLE = get_editor_style()

MAIN_WINDOW_STYLE = get_main_window_style()

BUTTON_STYLE = get_standard_button_style()

GRID_LAYOUT_STYLE = get_grid_layout_style()

PLACEHOLDER_STYLE = get_placeholder_style()

MENU_STYLE = get_menu_style()

MENU_BUTTON_STYLE = get_menu_button_style()

SMALL_MENU_BUTTON_STYLE = get_small_menu_button_style()

STANDARD_BUTTON_STYLE = get_standard_button_style()

TERMINAL_STYLE = get_terminal_style()

FILE_TAB_STYLE = get_file_tab_style()

FONT_DROPDOWN_STYLE = get_font_dropdown_style()

SETTINGS_STYLE = get_settings_style()

COMPLETION_POPUP_STYLE = get_completion_popup_style()

# Keep the constant
EDITOR_FONT_SIZE = 20