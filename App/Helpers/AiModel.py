from PyQt5.QtCore import  QThread, pyqtSignal
import google.generativeai as genai





class AiThread(QThread):
    response_signal  = pyqtSignal(str)
    error_signal = pyqtSignal(str)

    def __init__(self, ai_model, user_text, file_content=None):
        super().__init__()
        self.ai_model = ai_model
        self.user_text = user_text
        self.file_content = file_content

    def run(self):
        try:
            # This runs in a separate thread
            response = self.ai_model.ask_question(
                user_text=self.user_text, 
                file_content=self.file_content
            )
            # Emit the response back to the main thread
            self.response_signal.emit(response)


            
        except Exception as e:
            # Emit error back to the main thread
            self.error_signal.emit(str(e))

class AiModel:
    def __init__(self, api_key,   model = "gemini-2.5-flash"): #inainte era 1.5
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def read_file(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()

    def ask_question(self, user_text, file_content = None):
        message =  f"{user_text}\n\nThe current opened_file has: {file_content}" if file_content else f"{user_text}\n\n"

        received = self.model.generate_content(message)
        return received.text


# if __name__ == "__main__":
    
#     import sys
#     from PyQt5.QtWidgets import QApplication

#     app = QApplication(sys.argv)
#     widget = ChatWidget()
#     widget.show()
#     sys.exit(app.exec_())


