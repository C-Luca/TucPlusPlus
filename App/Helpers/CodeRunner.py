import cmd
import sys
from PyQt5.QtWidgets import QPlainTextEdit, QApplication
from PyQt5 import QtCore
from PyQt5.QtCore import QProcess, QTimer
import os
import subprocess
import shutil
import re

from App.Widgets.OutputPanel import OutputPanel
from App.Widgets.ProblemsWidget import Problem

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
        self._last_build_ok = False
        self._action_run_btn_default_style = None
        self._ready_btn_default_style = None
        self._ready_btn_highlighted = False
        self._shine_timer = None
        self._shine_phase = 0

        # Output panel (Build vs Program)
        self.output = OutputPanel()
        self.input = Input()

        self.output_tab_number = output_tab_number
        # Buttons:
        # - action_run_button: triggers compilation/run (bottom "Run Code" button)
        # - ready_button: visual indicator for readiness (top "Run" menu pill)
        self.action_run_button = None
        self.ready_button = None
        self.stop_button = None
        self.bind_ui_buttons()

    def bind_ui_buttons(self):
        """(Re)bind Run/Stop buttons safely, avoiding double connections."""
        # Prefer explicit UI buttons if present (original toolbar exposes ui.run_button/ui.stop_button).
        run_btn = getattr(self.ui, "run_button", None)
        stop_btn = getattr(self.ui, "stop_button", None)
        # Top menu pill "Run" for readiness highlight (does not trigger run_code).
        ready_btn = None
        try:
            if hasattr(self.ui, "sections") and hasattr(self.ui, "section_names"):
                ready_btn = self.ui.sections[self.ui.section_names.index("Run")]
        except Exception:
            ready_btn = None

        # Disconnect old handlers to avoid double invocation.
        if self.action_run_button is not None:
            try:
                self.action_run_button.clicked.disconnect(self.run_code)
            except Exception:
                pass
        if self.stop_button is not None:
            try:
                self.stop_button.clicked.disconnect(self.abort_run)
            except Exception:
                pass

        self.action_run_button = run_btn
        self.ready_button = ready_btn or run_btn
        self.stop_button = stop_btn

        if self.action_run_button is not None:
            try:
                self._action_run_btn_default_style = self.action_run_button.styleSheet()
            except Exception:
                self._action_run_btn_default_style = None
            try:
                self.action_run_button.clicked.connect(self.run_code)
            except Exception:
                pass

        if self.ready_button is not None:
            try:
                self._ready_btn_default_style = self.ready_button.styleSheet()
            except Exception:
                self._ready_btn_default_style = None

        if self.stop_button is not None:
            try:
                self.stop_button.clicked.connect(self.abort_run)
            except Exception:
                pass

        # Initial state
        self._set_run_ui_state("Ready", running=False, allow_run=True)

    def _has_current_errors(self) -> bool:
        try:
            if hasattr(self.ui, "plainTextEdit") and self.ui.plainTextEdit and hasattr(self.ui.plainTextEdit, "highlighter"):
                return bool(getattr(self.ui.plainTextEdit.highlighter, "errors", []))
        except Exception:
            pass
        return False

    def _set_ready_button_highlight(self, enabled: bool):
        if self.ready_button is None:
            return
        enabled = bool(enabled)
        if enabled == self._ready_btn_highlighted:
            return
        self._ready_btn_highlighted = enabled

        if not enabled:
            # Stop pulsing glow
            try:
                if self._shine_timer is not None:
                    self._shine_timer.stop()
            except Exception:
                pass
            if self._ready_btn_default_style is not None:
                self.ready_button.setStyleSheet(self._ready_btn_default_style)
            return

        # Start pulsing glow (a "shine" effect) while Ready.
        self._shine_phase = 0
        if self._shine_timer is None:
            self._shine_timer = QTimer()
            self._shine_timer.setInterval(550)
            self._shine_timer.timeout.connect(self._tick_ready_shine)
        self._tick_ready_shine()
        self._shine_timer.start()

    def _tick_ready_shine(self):
        """Toggle between two styles to simulate a glow/pulse."""
        if not self._ready_btn_highlighted or self.ready_button is None:
            return
        self._shine_phase = (self._shine_phase + 1) % 2
        base = self._ready_btn_default_style or ""
        if self._shine_phase == 0:
            glow = """
            QPushButton {
                border: 2px solid #78A083;
                background-color: #2d3b37;
            }
            """
        else:
            glow = """
            QPushButton {
                border: 2px solid #aee9d1;
                background-color: #355246;
            }
            """
        hover = """
        QPushButton:hover {
            background-color: #3a5a4c;
        }
        """
        self.ready_button.setStyleSheet(base + "\n" + glow + "\n" + hover)

    def refresh_ready_highlight(self):
        """Call when diagnostics change."""
        self._set_ready_button_highlight(self._last_build_ok and (not self._has_current_errors()) and self.run_process is None)

    def _set_run_ui_state(self, status_text: str, *, running: bool = False, allow_run: bool = True):
        """Update status + stop enablement + Run ready highlight."""
        # Optional status label (new UI)
        try:
            if hasattr(self.ui, "run_status_label") and self.ui.run_status_label is not None:
                self.ui.run_status_label.setText(status_text)
        except Exception:
            pass

        # Stop enablement
        try:
            if self.stop_button is not None:
                self.stop_button.setEnabled(bool(running))
        except Exception:
            pass

        # Run enablement
        try:
            if self.action_run_button is not None:
                self.action_run_button.setEnabled(bool(allow_run))
        except Exception:
            pass

        # Highlight when ready and no errors
        if status_text == "Ready":
            self.refresh_ready_highlight()
        else:
            self._set_ready_button_highlight(False)

    def _parse_build_diagnostics(self, stderr_text: str):
        """Parse g++/clang++ style diagnostics into Problems + squiggles."""
        problems = []
        squiggles = []
        if not stderr_text:
            return problems, squiggles

        # Example: C:/path/file.cpp:12:5: error: message...
        diag_re = re.compile(r"^(?P<file>.+?):(?P<line>\d+):(?P<col>\d+):\s*(?P<sev>warning|error):\s*(?P<msg>.*)$")

        class _Squiggle:
            def __init__(self, line, column_start, column_end, message):
                self.line = line
                self.column_start = column_start
                self.column_end = column_end
                self.message = message

        for raw in stderr_text.splitlines():
            m = diag_re.match(raw.strip())
            if not m:
                continue
            fp = m.group("file")
            line = int(m.group("line"))
            col = int(m.group("col"))
            sev = m.group("sev")
            msg = m.group("msg")
            problems.append(Problem(
                file_path=fp,
                line=line,
                column=col,
                severity=sev,
                message=msg,
                source="build",
            ))
            if sev == "error":
                # Highlighter uses 0-based line/col.
                squiggles.append(_Squiggle(line - 1, max(0, col - 1), max(0, col), msg))

        return problems, squiggles






    def abort_run(self):
        print("Abort Run")
        if self.run_process:
            self._set_run_ui_state("Ready", running=False, allow_run=True)
            self.end_time = QtCore.QDateTime.currentMSecsSinceEpoch() / 1000.0
            self.run_process.kill()
            self.run_process.waitForFinished()
            self.run_process = None
            try:
                self.output.set_active_tab("Program")
                self.output.append_program("\n[Run aborted]\n")
            except Exception:
                pass
            if len(self.output_code) > 100000:
                self.output_code = self.output_code[-100000:] + "......."
            try:
                self.output.append_program(self.output_code)
                self.output.append_program(f"\nExecution time: {self.end_time - self.start_time:.2f} seconds\n")
            except Exception:
                pass
            try:
                if hasattr(self, "dot_timer") and self.dot_timer:
                    self.dot_timer.stop()
            except Exception:
                pass
            if self.action_run_button is not None:
                self.action_run_button.setEnabled(True)  # Re-enable the button after execution


    def run_code(self):
        """Compile and run the current file."""
        # if self.run_process:
        #     return

        self._last_build_ok = False
        if self.action_run_button is not None:
            self.action_run_button.setEnabled(False)  # Disable the button to prevent multiple clicks
        self._set_run_ui_state("Compiling", running=False, allow_run=False)
        # Ensure the UI repaints before blocking compilation.
        try:
            QApplication.processEvents()
        except Exception:
            pass

        current_index = self.ui.file_tab_bar.currentIndex()
        if current_index < 0 or current_index not in self.ui.file_tab_bar.editors:
            try:
                self.output.set_active_tab("Build")
                self.output.set_build("Error: Open or create a file to run.\n")
            except Exception:
                pass
            self._set_run_ui_state("Error", running=False, allow_run=True)
            return

        editor = self.ui.file_tab_bar.editors[current_index]
        if not editor.saved:
            self.ui.handle_save_file()  # Save the file before running
        file_path = editor.file_path
        if not file_path:
            try:
                self.output.set_active_tab("Build")
                self.output.set_build("Error: No file to run.\n")
            except Exception:
                pass
            self._set_run_ui_state("Error", running=False, allow_run=True)
            return

        # Compile the file
        file_directory = os.path.dirname(file_path)
        executable_file_name = os.path.basename(file_path).split(".")[0] + ".exe"

            

        self.ui.tab_widget.setTabVisible(self.output_tab_number, True)
        self.ui.tab_widget.setCurrentIndex(self.output_tab_number)
        try:
            self.output.set_active_tab("Build")
            self.output.clear_build()
            self.output.append_build("Compiling...\n")
        except Exception:
            pass

        base_path = os.path.dirname(os.path.abspath(sys.argv[0]))
        toolchain_bin = os.path.join(base_path, 'mingw64', 'bin')
        bundled_compiler_exe = os.path.join(toolchain_bin, 'g++.exe')
        compiler_exe = bundled_compiler_exe



        if COMPILER_EXE != "":  
            compiler_exe = COMPILER_EXE
        else:
            # Use bundled compiler only if it is complete (cc1plus exists).
            use_bundled = os.path.exists(bundled_compiler_exe)
            if use_bundled:
                try:
                    probe_env = os.environ.copy()
                    probe_env["PATH"] = os.pathsep.join([toolchain_bin, probe_env.get("PATH", "")])
                    probe = subprocess.run(
                        [bundled_compiler_exe, "--print-prog-name=cc1plus"],
                        env=probe_env,
                        text=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        timeout=3,
                    )
                    cc1plus_path = (probe.stdout or "").strip().strip('"')
                    # gcc may print a relative name like "cc1plus" or a relative path.
                    if cc1plus_path and not os.path.isabs(cc1plus_path):
                        # Common case: it's relative to the gcc libexec directory; try base_path first.
                        cc1plus_path = os.path.normpath(os.path.join(base_path, "mingw64", cc1plus_path))
                    if not cc1plus_path or not os.path.exists(cc1plus_path):
                        use_bundled = False
                except Exception:
                    use_bundled = False

            if not use_bundled:
                # Fall back to system compiler if the bundled toolchain is missing/incomplete.
                compiler_exe = shutil.which("g++") or "g++"

        # Adjust the compiler executable path as needed
        # self.compiler_exe = "g++"  # For Linux/MacOS, assuming g++ is in PATH

        command = [compiler_exe, file_path, "-o", os.path.join(file_directory, executable_file_name), "-static"]
        print("Compiling with command:", " ".join(command))



        
        env = os.environ.copy()
        # Important on Windows: g++ spawns cc1plus.exe, which needs to find runtime DLLs.
        # If PATH is overwritten, cc1plus can fail to start with:
        # "fatal error: cannot execute 'cc1plus': CreateProcess: No such file or directory"
        compiler_dir = os.path.dirname(compiler_exe) if os.path.isabs(compiler_exe) else ""
        prefix_paths = []
        if compiler_dir:
            prefix_paths.append(compiler_dir)
        # If we do have a bundled toolchain, keep it in PATH as well.
        if os.path.isdir(toolchain_bin) and toolchain_bin not in prefix_paths:
            prefix_paths.append(toolchain_bin)
        env["PATH"] = os.pathsep.join(prefix_paths + [env.get("PATH", "")])

        

        result = subprocess.run(
                    command,
                    cwd=base_path,  
                    env=env,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
        # result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Update Problems + squiggles from build output (errors and warnings).
        try:
            build_problems, build_squiggles = self._parse_build_diagnostics(result.stderr or "")
            if hasattr(self.ui, "plainTextEdit") and self.ui.plainTextEdit:
                if hasattr(self.ui.plainTextEdit, "set_problems"):
                    self.ui.plainTextEdit.set_problems(build_problems, source="build")
                if hasattr(self.ui.plainTextEdit, "set_build_errors"):
                    self.ui.plainTextEdit.set_build_errors(build_squiggles)
        except Exception:
            pass

        # Surface compiler warnings in Build output even on success.
        try:
            if result.returncode == 0 and (result.stderr or "").strip():
                self.output.set_active_tab("Build")
                self.output.append_build((result.stderr or "") + "\n")
        except Exception:
            pass

        if result.returncode != 0:
            try:
                self.output.set_active_tab("Build")
                self.output.set_build("Compilation Error:\n" + (result.stderr or "") + "\n")
            except Exception:
                pass
            # Auto-open Problems and focus first error.
            try:
                if hasattr(self.ui, "plainTextEdit") and hasattr(self.ui.plainTextEdit, "open_right_panel"):
                    self.ui.plainTextEdit.open_right_panel("Problems")
                    if hasattr(self.ui.plainTextEdit, "problems_widget") and self.ui.plainTextEdit.problems_widget:
                        self.ui.plainTextEdit.problems_widget.select_first_error()
            except Exception:
                pass
            self._set_run_ui_state("Error", running=False, allow_run=True)
            return

        self._last_build_ok = True
        self.refresh_ready_highlight()


        self.run_process = QProcess()

        run_command = os.path.join(file_directory, executable_file_name)

        self.start_time = QtCore.QDateTime.currentMSecsSinceEpoch() / 1000.0
        self.output_code = ""



        try:
            self.output.set_active_tab("Program")
            self.output.clear_program()
            self.output.append_program("Running...\n")
        except Exception:
            pass

        self.run_process.start(run_command, [])
        self.run_process.readyReadStandardOutput.connect(self.display_run_output)
        self.run_process.readyReadStandardError.connect(self.display_run_error)
        self._set_run_ui_state("Running", running=True, allow_run=False)


        input_text = self.input.toPlainText()
        if input_text:
            self.run_process.write(input_text.encode())
        self.run_process.closeWriteChannel()


        self.run_process.finished.connect(self.run_finished)


        # Keep output visible while running.
    
    def display_run_output(self):
        output = self.run_process.readAllStandardOutput().data().decode(errors="replace")
        self.output_code += output
        if len(self.output_code) > 100000:
            self.output_code = self.output_code[-100000:] 
        try:
            self.output.append_program(output)
        except Exception:
            pass

    def display_run_error(self):
        """Read and display stderr from the running process."""
        error_output = self.run_process.readAllStandardError().data().decode(errors="replace")
        self.output_code += error_output
        if len(self.output_code) > 100000:
            self.output_code = self.output_code[-100000:]
        try:
            self.output.append_program(error_output)
        except Exception:
            pass
    
    def run_finished(self):
        try:
            self.output.set_active_tab("Program")
            self.output.append_program("\n[Finished]\n")
        except Exception:
            pass
        self.run_process.close()
        self.run_process = None
        try:
            if hasattr(self, "dot_timer") and self.dot_timer:
                self.dot_timer.stop()
        except Exception:
            pass
        self.end_time = QtCore.QDateTime.currentMSecsSinceEpoch() / 1000.0
        try:
            self.output.append_program(f"Execution time: {self.end_time - self.start_time:.2f} seconds\n")
        except Exception:
            pass
        self._set_run_ui_state("Ready", running=False, allow_run=True)



    def print_running_output(self):
        # Legacy method kept for compatibility; output is streamed live now.
        return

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