from PyQt5.QtCore import QProcess, QObject
from PyQt5.QtWidgets import QMessageBox, QInputDialog
import os
import subprocess

class GitManager(QObject):
    """
    Lightweight Git helper that runs git commands in the repository path.
    By default repo_path = current working directory. The UI passes `ui` to be
    used as parent for message boxes.
    """
    def __init__(self, ui=None, repo_path=None):
        super().__init__()
        self.ui = ui
        self.repo_path = repo_path or os.getcwd()
        self.proc = None
        self._buffer = ""

    def set_repo_path(self, path):
        if path:
            self.repo_path = path

    def _start_process(self, program, args):
        # Async QProcess call; collects stdout/stderr and shows result at finish
        if self.proc:
            try:
                self.proc.kill()
            except Exception:
                pass

        self._buffer = ""
        self.proc = QProcess(self)
        self.proc.setWorkingDirectory(self.repo_path)
        self.proc.readyReadStandardOutput.connect(self._read_stdout)
        self.proc.readyReadStandardError.connect(self._read_stderr)
        self.proc.finished.connect(self._on_finished)
        self.proc.start(program, args)

    def _read_stdout(self):
        data = self.proc.readAllStandardOutput().data().decode("utf-8", errors="ignore")
        self._buffer += data

    def _read_stderr(self):
        data = self.proc.readAllStandardError().data().decode("utf-8", errors="ignore")
        self._buffer += data

    def _on_finished(self, exitCode, exitStatus):
        title = "Git Result"
        msg = self._buffer.strip() or f"Command finished (exit {exitCode})."
        parent = self.ui.centralwidget if self.ui and hasattr(self.ui, "centralwidget") else None
        QMessageBox.information(parent, title, msg)

    def pull(self):
        self._start_process("git", ["pull"])

    def push(self):
        self._start_process("git", ["push"])

    def status(self):
        self._start_process("git", ["status", "--short"])

    def commit_and_push(self):
        parent = self.ui.centralwidget if self.ui and hasattr(self.ui, "centralwidget") else None
        msg, ok = QInputDialog.getText(parent, "Commit message", "Enter commit message:")
        if not ok or not msg:
            return
        try:
            subprocess.run(["git", "add", "-A"], cwd=self.repo_path, check=True, capture_output=True, text=True)
            commit = subprocess.run(["git", "commit", "-m", msg], cwd=self.repo_path, capture_output=True, text=True)
            if commit.returncode != 0:
                # nothing to commit or commit failed
                out = commit.stdout + commit.stderr
                QMessageBox.information(parent, "Commit Result", out.strip() or "Nothing to commit or commit failed.")
                return
            # only push when commit succeeded
            push = subprocess.run(["git", "push"], cwd=self.repo_path, check=True, capture_output=True, text=True)
            out = commit.stdout + commit.stderr + "\n" + push.stdout + push.stderr
            QMessageBox.information(parent, "Commit & Push Result", out.strip() or "Done.")
        except subprocess.CalledProcessError as e:
            QMessageBox.critical(parent, "Git Error", e.stderr or str(e))
    
    def list_branches(self):
        """
        Return (branches_list, current_branch) by parsing `git branch` output.
        branches_list is a list of branch names (strings). current_branch is the active one or None.
        This is synchronous (uses subprocess) to make it simple to show a selection dialog.
        """
        try:
            res = subprocess.run(["git", "branch", "--no-color"], cwd=self.repo_path, capture_output=True, text=True, check=True)
        except subprocess.CalledProcessError as e:
            parent = self.ui.centralwidget if self.ui and hasattr(self.ui, "centralwidget") else None
            QMessageBox.critical(parent, "Git Error", e.stderr or str(e))
            return [], None

        lines = [ln.rstrip() for ln in res.stdout.splitlines() if ln.strip() != ""]
        branches = []
        current = None
        for ln in lines:
            ln_stripped = ln.lstrip()
            if ln_stripped.startswith("*"):
                # format: "* branch_name"
                name = ln_stripped[1:].strip()
                current = name
                branches.append(name)
            else:
                branches.append(ln_stripped)
        return branches, current

    def show_branch_selector(self):
        """
        Show a simple dialog with branches and allow checkout of a chosen branch.
        Marks the current branch in the list.
        """
        parent = self.ui.centralwidget if self.ui and hasattr(self.ui, "centralwidget") else None
        branches, current = self.list_branches()
        if not branches:
            QMessageBox.information(parent, "Branches", "No branches found or not a git repository.")
            return

        display = [f"{b} (current)" if b == current else b for b in branches]
        item, ok = QInputDialog.getItem(parent, "Branches", "Select branch to checkout:", display, 0, False)
        if not ok or not item:
            return

        # strip "(current)" suffix if present
        selected = item.replace(" (current)", "").strip()
        if selected == current:
            QMessageBox.information(parent, "Checkout", f"Already on branch '{current}'.")
            return

        self.checkout(selected)
    
    def checkout(self, branch_name):
        """
        Perform `git checkout <branch_name>` and show result.
        """
        parent = self.ui.centralwidget if self.ui and hasattr(self.ui, "centralwidget") else None
        try:
            res = subprocess.run(["git", "checkout", branch_name], cwd=self.repo_path, capture_output=True, text=True, check=True)
            out = (res.stdout or "") + (res.stderr or "")
            QMessageBox.information(parent, "Checkout Result", out.strip() or f"Switched to '{branch_name}'.")
        except subprocess.CalledProcessError as e:
            QMessageBox.critical(parent, "Git Error", e.stderr or str(e))