import cmd
import sys
from PyQt5.QtWidgets import QPlainTextEdit
from PyQt5 import QtCore
from PyQt5.QtCore import QProcess, QTimer
import os
import subprocess
from Utils.LSP.LspProcess import resource_path

# FOR LINUX/MACOS USERS:
COMPILER_EXE = "" # or another path for linux/macos
# change the self.compiler_exe variable in the __init__ method if needed

class Code_Runner:
    def __init__(self, ui, output_tab_number=2):
        self.ui = ui
        self.run_process = None
        self.output_code = None
        self.start_time = None
        self.end_time = None

        self.output = Output()
        self.input = Input()

        self.output_tab_number = output_tab_number

        self.run_button = None
        self.stop_button = None
        self.bind_ui_buttons()


    def bind_ui_buttons(self):
        run_btn = getattr(self.ui, "run_button", None)
        stop_btn = getattr(self.ui, "stop_button", None)

        # Disconnect old handlers to avoid double invocation.
        if self.run_button is not None:
            try:
                self.run_button.clicked.disconnect(self.run_code)
            except Exception:
                pass
        if self.stop_button is not None:
            try:
                self.stop_button.clicked.disconnect(self.abort_run)
            except Exception:
                pass

        self.run_button = run_btn
        self.stop_button = stop_btn

        # if self.run_button is not None:
        #     try:
        #         self._action_run_btn_default_style = self.run_button.styleSheet()
        #     except Exception:
        #         self._action_run_btn_default_style = None
        #     try:
        #         self.action_run_button.clicked.connect(self.run_code)
        #     except Exception:
        #         pass

        # if self.stop_button is not None:
        #     try:
        #         self.stop_button.clicked.connect(self.abort_run)
        #     except Exception:
        #         pass

    def abort_run(self):
        print("Abort Run")
        if self.run_process:
            self.end_time = QtCore.QDateTime.currentMSecsSinceEpoch() / 1000.0
            self.run_process.kill()
            self.run_process.waitForFinished()
            self.run_process = None
            self.output.clear()
            if len(self.output_code) > 100000:
                self.output_code = self.output_code[-100000:] + "......."
            self.output.appendPlainText("Run aborted.\nOutput:\n")
            self.output.appendPlainText(self.output_code)
            self.output.appendPlainText(f"Execution time: {self.end_time - self.start_time:.2f} seconds")
            self.dot_timer.stop()
            self.run_button.setEnabled(True)  # Re-enable the button after execution


    def run_code(self):


        # if self.run_process:
        #     return

        self.run_button.setEnabled(False)  # Disable the button to prevent multiple clicks

        current_index = self.ui.file_tab_bar.currentIndex()
        editor = self.ui.file_tab_bar.editors[current_index]
        if not editor.saved:
            self.ui.handle_save_file()  # Save the file before running
        file_path = editor.file_path
        if not file_path:
            self.output.clear()
            self.output.appendPlainText("Error: No file to run.")
            self.run_button.setEnabled(True)
            return

        # Compile the file
        file_directory = os.path.dirname(file_path)
        executable_file_name = os.path.basename(file_path).split(".")[0] + ".exe"

            

        self.ui.tab_widget.setTabVisible(self.output_tab_number, True)
        self.ui.tab_widget.setCurrentIndex(self.output_tab_number)

        # base_path = os.path.dirname(os.path.abspath(sys.argv[0]))

        from pathlib import Path
        base_path = Path(__file__).resolve().parents[2]

        toolchain_bin = os.path.join(base_path, 'mingw64', 'bin')
        compiler_exe = os.path.join(toolchain_bin, 'g++.exe') 
        gcc_path = os.path.join(base_path, 'mingw64', 'libexec', 'gcc', 'x86_64-w64-mingw32', '15.2.0')

        toolchain_bin = resource_path("../../mingw64/bin")
        compiler_exe = resource_path("../../mingw64/bin/g++.exe")
        gcc_path = resource_path("../../mingw64/libexec/gcc/x86_64-w64-mingw32/15.2.0")


        if COMPILER_EXE != "":  
            compiler_exe = COMPILER_EXE

        # Adjust the compiler executable path as needed
        # self.compiler_exe = "g++"  # For Linux/MacOS, assuming g++ is in PATH

        command = [compiler_exe, file_path, "-o", os.path.join(file_directory, executable_file_name), "-static"]
        print("Compiling with command:", " ".join(command))



        
        env = os.environ.copy()
        env["PATH"] = (
            toolchain_bin
            + os.pathsep
            + gcc_path
            + os.pathsep
            # + env["PATH"]
        )

        

        result = subprocess.run(
                    command,
                    cwd=base_path,  
                    env=env,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
        # result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if result.returncode != 0:
            self.output.clear()
            self.output.appendPlainText("Compilation Error:\n")
            self.output.appendPlainText(result.stderr)
            self.run_button.setEnabled(True)
            return


        self.run_process = QProcess()

        run_command = os.path.join(file_directory, executable_file_name)

        self.start_time = QtCore.QDateTime.currentMSecsSinceEpoch() / 1000.0
        self.output_code = ""



        self.run_process.start(run_command, [])
        self.run_process.readyReadStandardOutput.connect(self.display_run_output)


        input_text = self.input.toPlainText()
        if input_text:
            self.run_process.write(input_text.encode())
        self.run_process.closeWriteChannel()


        self.run_process.finished.connect(self.run_finished)


        self.print_running_output()
    
    def display_run_output(self):
        output = self.run_process.readAllStandardOutput().data().decode()
        self.output_code += output
        if len(self.output_code) > 100000:
            self.output_code = self.output_code[-100000:] 
    
    def run_finished(self):
        self.output.clear()
        self.output.appendPlainText("Execution Output:\n")
        self.output.appendPlainText(self.output_code)
        self.run_process.close()
        self.run_process = None
        self.dot_timer.stop()
        self.end_time = QtCore.QDateTime.currentMSecsSinceEpoch() / 1000.0
        self.output.appendPlainText(f"\nExecution time: {self.end_time - self.start_time:.2f} seconds")
        self.run_button.setEnabled(True)  # Re-enable the button after execution is finished



    def print_running_output(self):
        self.output.clear()
        self.output.appendPlainText("Running")
        self.dots = ""
        self.dot_timer = QTimer(self.output)
        self.dot_timer.setInterval(1000)
        def update_dots():
            if len(self.dots) < 3:
                self.dots += "."
            else:
                self.dots = "."
            self.output.clear()
            self.output.appendPlainText("Running" + self.dots)
        self.dot_timer.timeout.connect(update_dots)
        self.dot_timer.start()

class Output(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setObjectName("output")
        # self.setMinimumHeight(100)

class Input(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(False)
        self.setObjectName("input")
        # self.setMinimumHeight(100)
