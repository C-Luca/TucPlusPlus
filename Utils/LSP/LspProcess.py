from PyQt5.QtCore import QProcess, QThread, pyqtSignal, QObject, QTimer
import threading

import tempfile, json
from Utils.LSP import requests, logger, SymbolTreeParser
from App.Widgets.ProblemsWidget import Problem

Log = logger.Logger("lsp.log")

import sys, os

import sys
import os


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

def resource_path(relative):
    import sys
    base = getattr(sys, "_MEIPASS", None) or PROJECT_ROOT
    full_path = os.path.normpath(os.path.join(base, relative))

    if not os.path.exists(full_path):
        raise FileNotFoundError(f"File not found: {full_path}")

    return os.path.normpath(full_path)

# FOR LINUX/MACOS USERS:
LSP_PATH = resource_path("../../mingw64/bin/clangd.exe")
# LSP_PATH = "./mingw64/bin/clangd.exe"

VERBOSE_LSP_LOG = False  # Pretty JSON logging is expensive; enable only for debugging.


class _AstParseWorker(QObject):
    finished = pyqtSignal(object, int)  # (parsed_result, request_id)

    def __init__(self, message, request_id):
        super().__init__()
        self._message = message
        self._request_id = request_id

    def run(self):
        # Never let exceptions prevent thread shutdown.
        try:
            parser = SymbolTreeParser.SymbolTreeParser(self._message)
            result = parser.parse()
        except Exception as e:
            try:
                Log.logger.error(f"AST parse failed: {e}")
            except Exception:
                pass
            result = []
        try:
            self.finished.emit(result, self._request_id)
        except Exception:
            pass  # Signal may fail if receiver is gone during shutdown


class Error:
    def __init__(self, line, column_start, column_end, message, severity=1):
        self.line = line
        self.column_start = column_start
        self.column_end = column_end
        self.message = message
        self.severity = severity

    def __repr__(self):
        return f"Error(line={self.line}, column={self.column_start}, column_end = {self.column_end}, severity={self.severity}, message={self.message})"

class LspProcess():

    def __init__(self, editor ):
        self.editor = editor
        self.text_edit = editor.text_edit
        self.lsp_process = None
        self.version = 0
        self.temp_file_path = None
        self.temp_file_uri = None
        self.lsp_path = LSP_PATH
        # self.lsp_path = "/usr/bin/clangd-18" #calea pt linux
        self._requests = requests.Requests()

        # AST parsing (off the UI thread)
        self._ast_request_id = 0
        self._ast_thread = None
        self._ast_worker = None
        self._pending_ast_message = None
        self._finishing_threads = []  # Keep references to threads until they truly finish

        # Diagnostics debouncing (avoid expensive rehighlight spam)
        self._diagnostics_timer = QTimer()
        self._diagnostics_timer.setSingleShot(True)
        self._diagnostics_timer.timeout.connect(self._apply_pending_diagnostics)
        self._pending_errors = None
        self._pending_problems = None
        self._last_error_signature = None

    def initialize_lsp(self):
        self.create_temporary_file()

        self.lsp_process = QProcess()
        self.lsp_process.setProcessChannelMode(QProcess.MergedChannels)
        # ii spune ca stdOutput si StdError sunt pe acelasi canal
       
        self.lsp_process.start(self.lsp_path)

        if not self.lsp_process.waitForStarted(5000):
            # daca nu a inceput dupa 5 sec eroare
            Log.logger.error("Failed to start LSP process.")
            raise Exception("Failed to start LSP process.")
        Log.logger.info("LSP process started successfully.")

        self.lsp_process.readyReadStandardOutput.connect(self.handle_response)

        self.initialize_request()
    
    def initialize_request(self):
        req = self._requests.getInitializeRequest(self.lsp_process.processId())
        self.send_request(req)

    def send_request(self, message): 
        method = message['method']
        message = json.dumps(message)
        message_in_bytes = f"Content-Length: {len(message)}\r\n\r\n{message}".encode("utf-8")
        # formatul de sus e formatul standard pt requesturi LSP
        self.lsp_process.write(message_in_bytes)
        Log.logger.info(f"Request sent with method {method}")        

    def handle_hover(self, message):
        if  message['result']:
            contents = message['result']['contents']
            if isinstance(contents, dict) and 'value' in contents:
                hover_text = contents['value']
                self.editor.showHover(hover_text)
                Log.logger.info(f"Hover text: {hover_text}")
            else:
                Log.logger.warning("Hover response does not contain expected format.")
        else:
            Log.logger.warning("Hover response does not contain 'contents'.")

    def handle_response(self):
        # if not self.lsp_process or not hasattr(self.lsp_process, 'canReadLine'):
        #     return
        # if self.lsp_process.state() != QProcess.Running:
        #     return

        if not self.lsp_process:
            return

        while self.lsp_process.canReadLine():
            line = self.lsp_process.readLine()
            # intoarce un QByteArray si trb convertit in str
            line_string = line.data().decode("utf-8").strip()

            if line_string.startswith("Content-Length:"):
                Log.logger.info("Handling response from LSP")

                '''
                    mesajul e de forma
                    content-length: 1234

                    si un json de lungime 1234 cu inf necesare, pe noi ne intereseaza json-ul
                '''
                length = int(line_string.split(":")[1].strip())
                self.lsp_process.readLine() #citim o linie goala pt ca asa e format-ul :)) sunt detalii pe site-ul lsp

                json_in_bytes = self.lsp_process.read(length)

                try:
                    json_in_string = json_in_bytes.decode("utf-8")

                    payload = json.loads(json_in_string)
                    if VERBOSE_LSP_LOG:
                        formatted_json = json.dumps(payload, indent=2)
                        Log.logger.info(f"Received response: {formatted_json}")
                    else:
                        method = payload.get("method")
                        msg_id = payload.get("id")
                        Log.logger.info(f"Received response (method={method}, id={msg_id}, bytes={length})")

                    self.handle_message(payload)
                except UnicodeDecodeError as e:
                    Log.logger.error(f"Failed to decode response: {e}")
                    # raise e
                except json.JSONDecodeError as e:
                    Log.logger.error(f"Failed to parse JSON response: {e}")
                    # raise e

    def handle_message(self, message):
        if 'method' in message:
            match message['method']:
                case 'textDocument/publishDiagnostics':
                    Log.logger.info("Diagnostics received from LSP.")
                    self.handle_diagnostics(message)
        elif 'result' in message:
            match message['id']:
                case 0:
                    # in acest caz e raspunsul la request ul de initializare
                    # pt id-uri in reqests.py e id-ul fiecaruai pus de mine, tre doar sa fie unic
                    # momentan 0 - initializare, 1 - completion
                    Log.logger.info("LSP initialized successfully.")
                    # tre acum sa ii spunem sa deschidem documentul
                    self.open_document()
                case 1:
                    Log.logger.info("Received a completion response from LSP.")
                    self.handle_completion(message)
                    self.editor.completion_popup.show_completions()
                case 2:
                    Log.logger.info("Received hover response.")
                    self.handle_hover(message)
                case 3:
                    Log.logger.info(f"Received document symbols.")
                    self.handle_document_symbols(message)
                case 4:
                    Log.logger.info("Received ast clangd tree.")
                    self.handle_ast_document(message)
                case default:
                    Log.logger.warning(f"Unhandled message ID: {message['id']}")

    def get_kind(self, kind, detail):
        if kind in (5, 23):
            return detail or "struct"
        if kind == 6:
            return  detail or "method"
        if kind == 8:
            return  detail or "field"
        if kind == 12:
            return  detail or "function"
        if kind == 13:
            return detail or "using"
        return  detail or "symbol"

    def add_symbol(self, tree, parent_item, symbol):
        kind = symbol.get("kind")
        name = symbol.get("name", "")
        detail = symbol.get("detail", "")

        # Decide where to insert
        if parent_item is None:
            item = tree.add_top_level(name, self.get_kind(kind, detail))
        else:
            item = tree.add_child(parent_item, name, self.get_kind(kind, detail))

        # Expand structs/classes 
        if kind in (5, 23):  
            item.setExpanded(True)

        for child in symbol.get("children", []):
            self.add_symbol(tree, item, child)

    def handle_document_symbols(self, message):
        tree = getattr(self.editor, "outline_tree", None)
        if tree is None:
            return
        tree.clear_symbols()

        results = message.get("result", [])

        for symbol in results:
            self.add_symbol(tree, None, symbol)

        tree.adjust_tree_width()
        try:
            self.editor._update_outline_empty_state()
        except Exception:
            pass

    def handle_ast_document(self, message):
        # Parse the AST off the UI thread. If a parse is already running, keep only the latest request.
        if self._ast_thread is not None:
            self._pending_ast_message = message
            return

        self._start_ast_parse(message)

    def _start_ast_parse(self, message):
        self._ast_request_id += 1
        request_id = self._ast_request_id

        thread = QThread()
        worker = _AstParseWorker(message, request_id)
        worker.moveToThread(thread)

        thread.started.connect(worker.run)
        worker.finished.connect(self._on_ast_parsed)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        # Use a closure to clean up the thread reference after it truly finishes
        thread.finished.connect(lambda t=thread: self._cleanup_finished_thread(t))

        self._ast_thread = thread
        self._ast_worker = worker
        thread.start()

    def _cleanup_finished_thread(self, thread):
        """Remove finished thread from our tracking lists."""
        try:
            if thread in self._finishing_threads:
                self._finishing_threads.remove(thread)
            thread.deleteLater()
        except Exception:
            pass

    def _on_ast_parsed(self, parsed_result, request_id):
        # Move the thread to finishing list instead of setting to None immediately.
        # The thread is still in the process of quitting at this point, so we need
        # to keep a reference until thread.finished is emitted.
        if self._ast_thread is not None:
            self._finishing_threads.append(self._ast_thread)
        self._ast_thread = None
        self._ast_worker = None

        # Ignore stale results.
        if request_id != self._ast_request_id:
            return

        try:
            if hasattr(self.editor, "outline_tree") and self.editor.outline_tree is not None:
                self.editor.outline_tree.from_ast_parser(parsed_result)
                try:
                    self.editor._update_outline_empty_state()
                except Exception:
                    pass
        except Exception as e:
            Log.logger.error(f"Failed to update AST symbols: {e}")

        # If a newer AST request arrived while we were parsing, process it now (latest only).
        if self._pending_ast_message is not None:
            pending = self._pending_ast_message
            self._pending_ast_message = None
            self._start_ast_parse(pending)

    def handle_diagnostics(self, message):  
        # return
        diagnostics = message['params']['diagnostics']
        problems = []
        squiggle_errors = []
        if diagnostics:
            for diagnostic in diagnostics: 
                severity = diagnostic.get('severity', 1)  # 1=error, 2=warning
                sev_name = "error" if severity == 1 else "warning"
                error_line = diagnostic['range']['start']['line'] 
                error_line_end = diagnostic['range']['end']['line']
                error_start = diagnostic['range']['start']['character']
                error_end = diagnostic['range']['end']['character']
                msg = diagnostic.get('message', '')

                file_path = ""
                try:
                    file_path = getattr(self.editor.text_edit, "file_path", "") or ""
                except Exception:
                    file_path = ""

                # Problems list gets both errors and warnings.
                problems.append(Problem(
                    file_path=file_path,
                    line=int(error_line) + 1,
                    column=int(error_start) + 1,
                    severity=sev_name,
                    message=msg,
                    source="lsp",
                ))

                # Squiggles only for errors on single-line ranges.
                if severity == 1 and error_line == error_line_end:
                    squiggle_errors.append(Error(error_line, error_start, error_end, msg, severity=severity))

        signature = [(e.line, e.column_start, e.column_end, e.severity, e.message) for e in squiggle_errors]
        if signature == self._last_error_signature:
            return

        self._pending_errors = squiggle_errors
        self._pending_problems = problems
        self._last_error_signature = signature
        # Debounce expensive rehighlight calls (diagnostics often arrive in bursts).
        self._diagnostics_timer.start(60)
        Log.logger.info(f"Errors received: {signature}")

    def _apply_pending_diagnostics(self):
        if self._pending_errors is None:
            return
        # Update Problems list (if supported by the editor UI)
        try:
            if hasattr(self.editor, "set_problems"):
                self.editor.set_problems(self._pending_problems or [], source="lsp")
        except Exception:
            pass

        # Update inline squiggles
        if hasattr(self.editor, "set_lsp_errors"):
            try:
                self.editor.set_lsp_errors(self._pending_errors)
            except Exception:
                pass
        else:
            self.editor.highlighter.errors = self._pending_errors
        self._pending_errors = None
        self._pending_problems = None
        try:
            if not hasattr(self.editor, "set_lsp_errors"):
                self.editor.highlighter.rehighlight()
        except Exception:
            pass
   
    def open_document(self):
        text = self.text_edit.toPlainText()
        notification = self._requests.getOpenDocument(self.temp_file_uri, text, self.version)
        self.send_request(notification)

    def handle_completion(self, message):
        result = message['result']['items']
        completions = []
        for item in result:
            text = item['insertText']
            completions.append(text)
        self.editor.completion_popup.completion_words.clear()
        self.editor.completion_popup.completion_words = completions
        Log.logger.info(f"Completions received: {self.editor.completion_words}")
    
    def create_temporary_file(self):
        # avem nevoie de un fisier temporar pt a putea lucra cu modificarile curente, fara a fi nevoie sa salvam totimpul
        if hasattr(self, 'temp_file'):
            self.temp_file.close()
        
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".cpp", mode = "w+")
        self.temp_file_path = self.temp_file.name
        self.temp_file_uri = "file://" + self.temp_file_path.replace("\\", "/")
        Log.logger.info(f"Temporary file created: {self.temp_file_path}")

    def rewrite_temp_file(self):
        if not hasattr(self, 'temp_file') or self.temp_file.closed:
            self.create_temporary_file()
            
        text = self.text_edit.toPlainText()
        self.temp_file.seek(0)  
        self.temp_file.truncate() # stergem ce era in el  
        self.temp_file.write(text)
        self.temp_file.flush()  # ne asiguram ca s-a bagat tot
        Log.logger.info(f"Updated temporary file {self.temp_file_path}")
    
    def sync_document(self):
        text = self.text_edit.toPlainText()
        self.version += 1
        change_notification = self._requests.changeNotification(text, self.temp_file_uri, self.version)
        self.send_request(change_notification)
    
    def get_completion(self):
        cursor = self.text_edit.textCursor()
        line = cursor.blockNumber()
        column = cursor.columnNumber()

        request = self._requests.getCompletionRequest(self.temp_file_uri, line, column)
        self.send_request(request)

    def text_change(self):
        self.rewrite_temp_file()
        self.sync_document()

    def get_document_symbols(self):
        request = self._requests.getDocumentAST(self.temp_file_uri)
        self.send_request(request)

    def get_document_ast(self):
        request = self._requests.getDocumentAST(self.temp_file_uri)
        self.send_request(request)


    # def shutdown(self):
    #     if not self.lsp_process:
    #         return

    #     if self.lsp_process.state() != QProcess.NotRunning:
    #         self.lsp_process.terminate()
    #         self.lsp_process.waitForFinished(2000)

    #     self.lsp_process.readyReadStandardOutput.disconnect()
    #     self.lsp_process.readyReadStandardError.disconnect()

    #     self.lsp_process.deleteLater()
    #     self.lsp_process = None

    def shutdown(self):
        if self.lsp_process is not None:
            # self.lsp_process.kill()
            # self.lsp_process.close()
            # self.lsp_process = None
            # Log.logger.info("LSP process shut down successfully.")
            try:
                # Prevent any delayed UI updates during shutdown.
                try:
                    self._diagnostics_timer.stop()
                except Exception:
                    pass
                self._pending_errors = None
                self._pending_ast_message = None
                # Invalidate any in-flight AST parse results.
                self._ast_request_id += 1

                # Stop any running AST parse thread to avoid:
                # "QThread: Destroyed while thread is still running"
                try:
                    if self._ast_thread is not None and self._ast_thread.isRunning():
                        self._ast_thread.quit()
                        self._ast_thread.wait(500)
                        if self._ast_thread.isRunning():
                            self._ast_thread.terminate()
                            self._ast_thread.wait(500)
                except Exception:
                    pass
                self._ast_thread = None
                self._ast_worker = None

                # Also clean up any threads that are finishing
                try:
                    for t in list(self._finishing_threads):
                        if t is not None and t.isRunning():
                            t.quit()
                            t.wait(200)
                            if t.isRunning():
                                t.terminate()
                                t.wait(200)
                    self._finishing_threads.clear()
                except Exception:
                    pass

                # self.lsp_process.readAllStandardOutput.disconnect()

                if self.lsp_process.state() == QProcess.Running:
                    shutdown_request = self._requests.getShutdownRequest()
                    self.send_request(shutdown_request)

                    exit_request = self._requests.getExitRequest()
                    self.send_request(exit_request)

                    if not self.lsp_process.waitForFinished(3000):
                        Log.logger.warning("LSP process didn't shut down gracefully, forcing termination...")
                        self.lsp_process.kill()
                        self.lsp_process.waitForFinished(1000)  

                self.lsp_process.close()
                self.lsp_process.deleteLater()
                self.lsp_process = None
                Log.logger.info("LSP process shut down successfully.")

            except Exception as e:
                Log.logger.error(f"Error disconnecting from LSP process: {e}")

                if self.lsp_process:
                    try:
                        self.lsp_process.kill()
                        self.lsp_process.waitForFinished(1000)

                        self.lsp_process.close()
                        self.lsp_process.deleteLater()
                    except:
                        pass
                    self.lsp_process = None

    def restart(self):
        if self.lsp_process is not None:
            self.shutdown()
            self.initialize_lsp()
            Log.logger.info("LSP process restarted successfully.")
        else:
            Log.logger.error("LSP process is not running, cannot restart.")
