
import subprocess
from PyQt5.QtCore import QObject, pyqtSignal


class FormatWorker(QObject):
    
    finished = pyqtSignal(str, int, int)  # (formatted_code, cursor_pos, version)
    failed = pyqtSignal(str)
    
    def __init__(self, clang_format_path: str, code: str, cursor_pos: int, version: int):
        super().__init__()
        self._clang_format_path = clang_format_path
        self._code = code
        self._cursor_pos = cursor_pos
        self._version = version
    
    def run(self):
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
