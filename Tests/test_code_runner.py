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
    runner.output = Mock()

    x = 5
    y = 6
    runner.input.setPlainText(f"{x} {y}\n")

    runner.run_code()

    qtbot.waitUntil(
        lambda: runner.run_process is None,
        timeout=5000
    )

    calls = runner.output.append_program.call_args_list
    outputStr = f"Value: {x} Value: {y} Sum: {x+y}"
    assert calls[1].args[0].strip() == outputStr

def test_run_code_no_input(qtbot, tmp_path):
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
    runner.output = Mock()

    runner.run_code()

    qtbot.waitUntil(
        lambda: runner.run_process is None,
        timeout=5000
    )

    calls = runner.output.append_program.call_args_list

    assert "Hello World 2" == calls[1].args[0]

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

    runner.output = Mock()

    runner.run_code()

    qtbot.waitUntil(lambda: runner.run_process is None, timeout=5000)

    output_text = runner.output.set_build.call_args[0][0]

    assert "Compilation Error" in output_text



def test_abort_run_real_process(qtbot, tmp_path):
    # 1. Write infinite loop C++ program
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
    runner.output = Mock()
    runner.action_run_button = Mock()
    runner.stop_button = Mock()

    # 2. Start the run
    runner.run_code()

    # 3. Wait a tiny bit to let process start
    qtbot.wait(100)  # 100 ms

    # 4. Abort the run
    runner.abort_run()

    # 5. Assertions
    # Output panel got "[Run aborted]"
    runner.output.append_program.assert_any_call("\n[Run aborted]\n")
    
    # Process is gone
    assert runner.run_process is None

    # Run button re-enabled
    runner.action_run_button.setEnabled.assert_called_with(True)