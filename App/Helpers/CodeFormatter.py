"""
Code formatting utilities for the IDE.

This module provides background code formatting using clang-format.
"""

import subprocess
from PyQt5.QtCore import QObject, pyqtSignal


class FormatWorker(QObject):
    """
    Background worker for code formatting.
    
    Runs clang-format in a separate thread to avoid blocking the UI.
    
    Signals:
        finished(str, int, int): Emitted when formatting completes successfully
            - formatted_code: The formatted code
            - cursor_pos: Original cursor position
            - version: Format version number
        failed(str): Emitted when formatting fails with error message
    """
    
    finished = pyqtSignal(str, int, int)  # (formatted_code, cursor_pos, version)
    failed = pyqtSignal(str)
    
    def __init__(self, clang_format_path: str, code: str, cursor_pos: int, version: int):
        """
        Initialize the format worker.
        
        Args:
            clang_format_path: Path to clang-format executable
            code: The code to format
            cursor_pos: Current cursor position
            version: Format version for tracking
        """
        super().__init__()
        self._clang_format_path = clang_format_path
        self._code = code
        self._cursor_pos = cursor_pos
        self._version = version
    
    def run(self):
        """
        Execute the formatting operation.
        
        Runs clang-format as a subprocess and emits either
        finished() or failed() signal based on result.
        """
        try:
            proc = subprocess.run(
                [self._clang_format_path],
                input=self._code.encode("utf-8"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True,
                timeout=30,
            )
            formatted_code = proc.stdout.decode("utf-8")
            self.finished.emit(formatted_code, self._cursor_pos, self._version)
        except subprocess.TimeoutExpired as e:
            self.failed.emit(f"Formatting timed out after 30 seconds: {e}")
        except subprocess.CalledProcessError as e:
            stderr = e.stderr.decode("utf-8") if e.stderr else str(e)
            self.failed.emit(f"clang-format error: {stderr}")
        except FileNotFoundError:
            self.failed.emit("clang-format not found. Please install it or check the path.")
        except Exception as e:
            self.failed.emit(str(e))


def find_clang_format() -> str:
    """
    Find the clang-format executable.
    
    Returns:
        Path to clang-format, or "clang-format" if not found
        (relies on system PATH)
    """
    import shutil
    
    # Check common locations
    paths_to_check = [
        "clang-format",
        "/usr/bin/clang-format",
        "/usr/local/bin/clang-format",
        "C:/Program Files/LLVM/bin/clang-format.exe",
        "C:/Program Files (x86)/LLVM/bin/clang-format.exe",
    ]
    
    for path in paths_to_check:
        if shutil.which(path):
            return path
    
    # Fallback - assume it's in PATH
    return "clang-format"


# Alias for backward compatibility
_FormatWorker = FormatWorker
