import sys, os, subprocess, time, signal
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout,
    QPlainTextEdit
)
from PyQt5.QtCore import (
    QThread, pyqtSignal, QObject, Qt
)
from PyQt5.QtGui import QFont, QTextCursor


TERMINAL_FONT = QFont("Courier New", 10)
TERMINAL_CSS = """background-color: #2D2D2D; color: #CCCCCC; border: none; padding: 10px;"""

LINUX_SHELL_COMMAND = ["bash", '-i']
LINUX_ERROR_MESSAGE = "Error: Unable to start bash shell. Please ensure bash is installed and accessible."
WINDOWS_SHELL_COMMAND = ['powershell.exe', '-NoExit', '-ExecutionPolicy', 'Bypass']
WINDOWS_ERROR_MESSAGE = "Error: Unable to start PowerShell. Please ensure PowerShell is installed and accessible."


IS_WINDOWS = sys.platform.startswith('win')


if IS_WINDOWS:
    CREATE_NEW_PROCESS_GROUP = 0x00000200  # Windows flag

class TerminalReader(QObject):
    outputReceived = pyqtSignal(str) # signal for output lines
    errorReceived = pyqtSignal(str) # signal for error lines
    finished = pyqtSignal() # signal for process finished

    def __init__(self, process):
        super().__init__()
        self.process = process # prcess pipe for reading output
        self.isRunning = True

    def run(self):
        while self.isRunning:
            try:

                output = os.read(self.process.fileno(), 1024)

                if output:
                    decodedOutput = output.decode('utf-8', errors='ignore')
                    self.outputReceived.emit(decodedOutput)
                else:
                  # if no output, sleep briefly to avoid hogging the cpu power
                  time.sleep(0.1)   
            except OSError:
                print("Process terminated. OS error caught.")
                self.isRunning = False
            except Exception as e:
                self.errorReceived.emit(f"Error reading the process output: {str(e)}\n")
                self.isRunning = False
                self.finished.emit()

    def stop(self):
        self.isRunning = False


class TerminalWidget(QWidget):

    def __init__(self):
        super().__init__()

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0) # remove margins

        self.terminal = QPlainTextEdit(self) # the terminal is just a plain text edit modified by us
        self.terminal.setFont(TERMINAL_FONT)
        self.terminal.setStyleSheet(TERMINAL_CSS)

        self.layout.addWidget(self.terminal)

        self.lastPosition = 0
        self.process = None

        self.startTerminalInstance()

        self.terminal.keyPressEvent = self.keyPressEvent

        self.commandHistory = []
        self.historyIndex = -1


    def startTerminalInstance(self):
        if IS_WINDOWS:
            shellCommand = WINDOWS_SHELL_COMMAND
            error_msg = WINDOWS_ERROR_MESSAGE
        else:
            shellCommand =  LINUX_SHELL_COMMAND
            error_msg = LINUX_ERROR_MESSAGE

        try:
            self.process = subprocess.Popen(
                shellCommand,
                stdin=subprocess.PIPE, # creates a pipe for stdin to send commands
                stdout=subprocess.PIPE, # creates a pipe for stdout to read output
                stderr=subprocess.STDOUT, # redirect stderr to stdout so we can read both from stdout
                bufsize=0, # data is sent immediately simulating real time input/output
                shell = False, # the command is run directly without going through a cmd.exe or bin/bash
                universal_newlines=False # encoding and decoding handled manually by us because python sometimes stupid
            )


            self.readerThread = QThread()
            self.terminalReader = TerminalReader(self.process.stdout)
            self.terminalReader.moveToThread(self.readerThread) # move the reader to a separate thread


            self.terminalReader.outputReceived.connect(self.handleOutput)
            self.terminalReader.errorReceived.connect(self.handleOutput)

            self.readerThread.started.connect(self.terminalReader.run)
            self.readerThread.finished.connect(self.terminalReader.stop)

            self.readerThread.start()

            self.terminal.setFocus()
        
        except FileNotFoundError:
            self.handleOutput(f"{error_msg}")
        except Exception as e:
            self.handleOutput(f"Error starting terminal: {str(e)}\n")

    def handleOutput(self, output):
        cursor = self.terminal.textCursor()

        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.terminal.setTextCursor(cursor)
        
        self.terminal.insertPlainText(output)

        self.lastPosition = self.terminal.document().characterCount() - 1

        self.terminal.ensureCursorVisible()
        self.terminal.setFocus()

    def keyPressEvent(self, e):
        cursor = self.terminal.textCursor()
        key  = e.key()
        modifiers = e.modifiers()

        navigationKeys  = [Qt.Key.Key_Left, Qt.Key.Key_Right]

        if key == Qt.Key.Key_Tab:
            self.handleAutocomplete()
            return


        if key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete) and modifiers in (Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.ShiftModifier, Qt.KeyboardModifier.ControlModifier):
            if cursor.position() <= self.lastPosition:
                return
            
            # Handle Ctrl+V or Shift+Insert (paste)
        
        if (key == Qt.Key.Key_V and modifiers == Qt.KeyboardModifier.ControlModifier) or \
        (key == Qt.Key.Key_Insert and modifiers == Qt.KeyboardModifier.ShiftModifier):
            if cursor.position() < self.lastPosition:
                return 

        if key == Qt.Key.Key_Up:
            if self.commandHistory and self.historyIndex > 0:
                self.historyIndex -= 1
                command = self.commandHistory[self.historyIndex]

                cursor.setPosition(self.lastPosition)
                cursor.movePosition(QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor)
                cursor.removeSelectedText()
                cursor.insertText(command)
                self.terminal.setTextCursor(cursor)
            return
        
        elif key == Qt.Key.Key_Down:
            if self.commandHistory and self.historyIndex <= len(self.commandHistory) - 1:
                self.historyIndex += 1
                if self.historyIndex >= len(self.commandHistory):
                    command = ""
                else:
                    command = self.commandHistory[self.historyIndex]

                cursor.setPosition(self.lastPosition)
                cursor.movePosition(QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor)
                cursor.removeSelectedText()
                cursor.insertText(command)
                self.terminal.setTextCursor(cursor)

        if key == Qt.Key.Key_Return or key == Qt.Key.Key_Enter:
            self.sendCommand()
        else:
            if cursor.position() < self.lastPosition and key not in navigationKeys:
                return
            QPlainTextEdit.keyPressEvent(self.terminal, e)

    def sendCommand(self):
        if self.process is None :
            self.handleOutput("Terminal process is not running.\n")
            return
        
        cursor = self.terminal.textCursor()
        cursor.setPosition(self.lastPosition)
        cursor.movePosition(QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor)

        command = cursor.selectedText().strip()

        self.terminal.insertPlainText("\n")

        try:
            input_bytes = (command + "\n").encode('utf-8')
            self.process.stdin.write(input_bytes)
            self.process.stdin.flush()

            self.lastPosition = self.terminal.document().characterCount()
            self.terminal.ensureCursorVisible()

            self.commandHistory.append(command)
            self.historyIndex = len(self.commandHistory)

        except BrokenPipeError:
            self.handleOutput("Error: Terminal process has terminated.\n")
            self.process = None
    
    def closeEvent(self, event):
        if hasattr(self, 'terminalReader'):
            self.terminalReader.stop()
        if hasattr(self, 'readerThread') and self.readerThread.isRunning():
            self.readerThread.quit()
        if hasattr(self, 'process') and self.process is not None:
            self.process.terminate()
            self.process.kill()
        
        super().closeEvent(event)



def main():
    import sys
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    # Create and show your terminal widget
    terminal_widget = TerminalWidget()
    terminal_widget.setWindowTitle("Embedded Terminal Test")
    terminal_widget.resize(800, 400)
    terminal_widget.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
