# TuC++
![tuc](https://github.com/user-attachments/assets/98b4982a-2592-4292-9fdf-27a5fd7b9789)
---------------------------------------------------------------------
The app was designed and developed by:
- Cuclea Luca - Nicolae
- Dan Andrei - Delian
- Gheboeanu Anita - Cristiana
- Leustean Andrei
- Szocs Luca
## Demo
https://www.youtube.com/watch?v=Cxp-6Hns4lM

## Product Vision

For beginner programmers excited to learn how to code, who need a reliable and, most importantly, easy-to-use software without going through unnecessary steps, TuC++ is a coding IDE that values a user-friendly interface, accessibility for everyone, and customizability. Unlike most modern IDEs, which can be overwhelming and packed with features beginners won’t realistically use, our product aims to deliver a fun and intuitive coding experience for those at the start of their journey.

## Scenarios 

- A developer opens the app and writes code and after running, they realise the program might never stop. Upon seeing this, they press the "Abort Run" button and the program stops.
- While writing lengthy code, the user wishes to be able to see all fields of a class, comfortably, without having to always scroll up and down or change between windows. They click the refresh button on the Information Widget, positioned on the right tab, which extracts the structure of the code and presents in an readable way.
- While writing erroneous code, the red squiggles appear below the corresponding lines. Upon hovering on them, a pop-up with information regarding the compilatioon error appears.
- The programmer doesn't know how to solve a problemm so they open the AI Chatbot on the right, allowing them to talk freely with the a dedicated model, which can help them solve their problem and even insert code directly in the file.
- Upon entering the application, the devlopper opens a folder which corresponds to a initialised GitHub repository. Afterwards, they change to a different branch, make the necessary changes and commit and push the code, all through the Git buttons offered in the Tools tab.

## User Stories

| ID | User story | Priority 
|----|-----------:|--------------------:|
| US-001 | As a user I want to be able to compile and run C++ code using the editor, on any Windows computer, regardless of the local environment. | High | 
| US-002 | As a user I want to be able to run a complete powershell instance. | High | 
| US-003 | As a user I want to be able to fully customize my themes and design. | Medium | 
| US-004 | As a user I want to be able to easily create/import/export custom themes, both for shortcut configurations and for style. | Medium | 
| US-005 | As a developer I want to have tests for most of the components. | High | 
| US-006 | As a user I want to be able to open large files quickly, with highlighting and completions. | High | 
| US-007 | As a user I want to be able to have an .exe which installs everything necessary to use the app. | High | 
| US-008 | As a user I want to be able to open PDFs in my editor. | Low | 
| US-009 | As a user I want to be able to use basic GitHub commands through a visual interface. | Medium | 
| US-010 | As a user I want to save my curent window configuration so that it opens automatically when reopening the editor | Low |

## Architectural Description

Our project follows the software development model of a Monolithic Architecture. We have chosen this model due to its simplicity, ease of management and its lack of overhead between services (as we need to establish a seamless communication between the components).

In the development process of the application, we used:
- Python 3.12.2: Easy to use and familiar to each member of the team.
- PyQt5: Used for the general implementation of the app, from design to functionalities. Chosen due to its flexibility and ease of use.
- mingw Compiler: We tried using several different infrastructures, but this one proved to be the most versatile for our uses.
- Language Server Protocols: Used in app for retrieving completion and hover information through a series of requests and notifications. It's the fastest and the most reliable way to retrieve information regarding the structure of the C++ program.

Compared to the intermediate deliverable, we managed to refine and complete the proposed tasks. We carried out with most ideas from the User Stories and enhanced them in the direction of fitting our users even better - from improving the design, in order to offer a cleaner editor and customizability, to adding new functionalities, like GitHub commands, folding, PDF-viewing, code-outline and templates. 

### The system diagram:
![TuC++ system diagram](system_diagram.png)

### The container diagram:
![TuC++ system diagram](container_diagram.png)

### The component diagram:
![TuC++ component diagram](component_diagram.png)

### Non-Functional Requirments:

- Performance - The application needs to return the expected output quickly to the user.
    - For running and formatting code, for parsing JSONs - We used separate threads, which do not block the UI.
    - For highlighting - Instead of parsing the whole document on every text change, we implemented a solution that highlights the visible blocks, while the rest are being dealt with, in the background, in multiple batches.
- Extensibility - We want to be able to add new functionalities and improvements without having to making big changes to the whole codespace.
    - We opted for taking a modular approach in code-writing by separating the scope of each class into smaller components, which can thereafter be replaced or improved upon.
- Testability - The application should be easily testable to allow the seamless integration of new features, without experiencing unexpected bugs.
    - For testing the core logic of the application, independentely of the GUI - Separation of the GUI and app logic: The Info Widget and the symbol parser can be tested on their own.
    - For mocking event triggers - Use of signals, which get triggered when certain conditions are met.

## UML state diagram

![TuC++ state diagram](image-2.png)

## QA

For testing, we planned on doing 3 things:
- Unit tests for verifying the behaviour of small components (to assure that the basic functionalities are not broken between versions - such as the SymbolTreeParser and Shortcut Manager tests):
  
```
  def test_line_column_parse():

    with open(filePath, 'r') as file:
        data = json.load(file)

    parser = SymbolTreeParser(ast_json=data)
    result = parser.parse()

    classNode = result[0]
    globalVarNode = result[1]
    mainNode = result[2]

    assert classNode["line"] + 1 == 5
    assert classNode["column"] + 1 == 1

    assert globalVarNode["line"] + 1 == 17
    assert globalVarNode["column"] + 1 == 1

    assert mainNode["line"] + 1 == 19
    assert mainNode["column"] + 1 == 1


    functieClasa = classNode["children"][1]
    varInFunc = functieClasa["children"][0]


    assert varInFunc["line"]+1 == 12
    assert varInFunc["column"]+1 == 7
```
- Integration tests for verifying the behaviour between the different components of the application (such as tests for the AI model or the editor class):

```
  def test_selection_change(editor:Editor, qtbot):
      testString = "HelloWorld"
      editor.text_edit.setPlainText(testString)
      
      cursor = editor.text_edit.textCursor()
      cursor.setPosition(0)
      cursor.setPosition(len(testString), QTextCursor.MoveMode.KeepAnchor)
      editor.text_edit.setTextCursor(cursor)
  
      with qtbot.waitSignal(editor.selectionChanged) as blocker:
          editor.text_edit.emit_selection_info()
      
      assert blocker.args[0] == len(testString)
```
- UI tests for testing the user interface itself (hovering, completions) such as this test for the editor:

```
  def test_hover_call(editor:Editor, qtbot):
    editor.Lsp.send_request = MagicMock()

    editor.text_edit.setPlainText("int x;")
    
    cursor = editor.text_edit.textCursor()

    block = editor.text_edit.document().findBlockByNumber(0)
    cursor.setPosition(block.position()+4);

    rectangle = editor.text_edit.cursorRect(cursor)

    editor.last_hover = rectangle.center()

    editor.show_hover()

    assert editor.Lsp.send_request.called
```
After a coverage report, we've managed to write tests covering 65% of the application.

## Security Analysis

Since our project is built to be mainly offline (as it is an app where most of the files reside locally), almost all vulnerabilities are mitigated. The only possible threat would be constituted by the interactions with the LSP server and the AI Chatbot, by introducing malicious commands. The first one is being dealt with through checking that the message recieved corresponds to a predeterminted structure.

## Maintenance

Due to the modular approach we have taken in writing code, it is easy to maintain and upgrade. A team of experienced programmers can comfortably streamline the workflow and a bug for one is not a bug for all. 

