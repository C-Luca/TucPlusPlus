import json
from Utils.LSP.SymbolTreeParser import SymbolTreeParser, SymbolTreeParserThread

filePath = "./Tests/utils/ast.json"

def test_parse_ast_json():
    with open(filePath, 'r') as file:
        data = json.load(file)

    parser = SymbolTreeParser(ast_json=data)
    result = parser.parse()

    classNode = result[0]
    globalVarNode = result[1]
    mainNode = result[2]

    assert classNode["name"] == "clasa"
    assert classNode["detail"] == "class/struct"
    assert classNode["type"] == "class"
    assert len(classNode["children"]) == 2

    classVarNode = classNode["children"][0]
    classFunction = classNode["children"][1]

    assert classVarNode["name"] == "varInClasa"
    assert classVarNode["detail"] == "int"
    assert classVarNode["type"] == "variable"

    assert classFunction["name"] == "functieCuClasa"
    assert classFunction["detail"] == "void (clasa)"
    assert classFunction["type"] == "function"
    assert len(classFunction["children"]) == 2

    funcVarNode = classFunction["children"][0]
    returnNode = classFunction["children"][1]

    assert funcVarNode["name"] == "variabilaInFunctie"
    assert funcVarNode["detail"] == "float"
    assert funcVarNode["type"] == "variable"
    
    assert returnNode["name"] == "return"
    assert returnNode["detail"] == ""
    assert returnNode["type"] == "return"

    assert globalVarNode["name"] == "global"
    assert globalVarNode["detail"] == "float"
    assert globalVarNode["type"] == "variable"
    
    assert mainNode["name"] == "main"
    assert mainNode["detail"] == "int ()"
    assert len(mainNode["children"]) == 2

    mainVar = mainNode["children"][0]
    returnMain = mainNode["children"][1]    
    
    assert mainVar["name"] == "localInMain"
    assert mainVar["detail"] == "int"
    assert mainVar["type"] == "variable"

    assert returnMain["name"] == "return"
    assert returnMain["detail"] == ""
    assert returnMain["type"] == "return"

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
    
def test_parser_thread():
    with open(filePath, 'r') as file:
        data = json.load(file)
    thread = SymbolTreeParserThread(data)

    assert thread.result is None

    thread.run()
    expected = SymbolTreeParser(data).parse()

    assert thread.result == expected



