import time
from pathlib import Path
from unittest.mock import Mock, MagicMock
from App.Helpers.CodeRunner import Code_Runner
from PyQt5.QtWidgets import QApplication


from unittest.mock import Mock

def test_run_code_with_input(qtbot, tmp_path):
    cpp_code = r'''
    #include <iostream>
    int main() {
        int x, y;
        std::cin >> x >> y;
        std::cout << "Value: " << x << " Value: "<< y << " Sum: "<<x+y;
        return 0;
    }
    '''
    cpp_file = tmp_path / "main.cpp"
    cpp_file.write_text(cpp_code)

    editor = Mock()
    editor.saved = True
    editor.file_path = str(cpp_file)

    ui = Mock()
    ui.file_tab_bar = Mock()
    ui.file_tab_bar.currentIndex.return_value = 0
    ui.file_tab_bar.editors = {0: editor}

    ui.tab_widget = Mock()
    ui.handle_save_file = Mock()

    runner = Code_Runner(ui)

    x = 5
    y = 6
    runner.input.setPlainText(f"{x} {y}\n")

    runner.run_code()

    qtbot.waitUntil(
        lambda: runner.run_process is None,
        timeout=5000
    )

    output = runner.output_code
    # calls = runner.output.append_program.call_args_list
    outputStr = f"Value: {x} Value: {y} Sum: {x+y}"
    assert output == outputStr

def test_run_code_no_input(qtbot, tmp_path):
    x=2
    cpp_code = r'''
    #include <iostream>
    int main() {
        int x=2;
        std::cout << "Hello World "<<x;
        return 0;
    }
    '''
    cpp_file = tmp_path / "main.cpp"
    cpp_file.write_text(cpp_code)

    editor = Mock()
    editor.saved = True
    editor.file_path = str(cpp_file)

    ui = Mock()
    ui.file_tab_bar = Mock()
    ui.file_tab_bar.currentIndex.return_value = 0
    ui.file_tab_bar.editors = {0: editor}

    ui.tab_widget = Mock()
    ui.handle_save_file = Mock()

    runner = Code_Runner(ui)

    runner.run_code()

    qtbot.waitUntil(
        lambda: runner.run_process is None,
        timeout=5000
    )

    output = runner.output_code
    output_str = f"Hello World {x}"
    assert output ==  output_str

def test_run_code_compilation_error(qtbot, tmp_path):
    cpp_code = r'''
    #include <iostream>
    int main() {
        std::cout << "Hello"
        return 0;
    }
    '''
    cpp_file = tmp_path / "main.cpp"
    cpp_file.write_text(cpp_code)

    editor = Mock()
    editor.saved = True
    editor.file_path = str(cpp_file)

    ui = Mock()
    ui.file_tab_bar = Mock()
    ui.file_tab_bar.currentIndex.return_value = 0
    ui.file_tab_bar.editors = {0: editor}

    ui.tab_widget = Mock()
    ui.handle_save_file = Mock()

    runner = Code_Runner(ui)

    runner.run_code()

    qtbot.waitUntil(lambda: runner.run_process is None, timeout=5000)

    output_text = runner.output.toPlainText()

    assert "Compilation Error" in output_text

def test_abort_run_real_process(qtbot, tmp_path):
    cpp_code = r'''
    #include <iostream>
    int main() {
        while(true) {}
        return 0;
    }
    '''
    cpp_file = tmp_path / "main.cpp"
    cpp_file.write_text(cpp_code)

    editor = Mock(saved=True, file_path=str(cpp_file))

    ui = Mock()
    ui.file_tab_bar = Mock()
    ui.file_tab_bar.currentIndex.return_value = 0
    ui.file_tab_bar.editors = {0: editor}
    ui.tab_widget = Mock()
    ui.handle_save_file = Mock()

    runner = Code_Runner(ui)

    runner.run_code()
   
    qtbot.wait(100)  

    runner.abort_run()

    output = runner.output.toPlainText()
    
    assert  "Run aborted" in output
