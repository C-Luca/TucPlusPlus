import threading


class SymbolTreeParserThread(threading.Thread):
    def __init__(self, ast_json):
        super().__init__()
        self.ast_json = ast_json
        self.result = None 
    def run(self):
        parser = SymbolTreeParser(self.ast_json)
        self.result = parser.parse()  



class SymbolTreeParser:
    def __init__(self, ast_json):
        self.ast_json = ast_json.get("result", {})

    def parse(self):
        return self.parse_node(self.ast_json)

    def parse_children(self, node):
        children = []
        for child in node.get("children", []):
            parsedchild = self.parse_node(child)
            if(parsedchild != [] ):
                children += parsedchild
        return children

    def getLineColumn(self, node):
        spanRange = node.get("range", {})
        start = spanRange.get("start", "")
        line = start.get("line", "")
        column = start.get("character", "")
        return line, column

    def parse_node(self, node):

        kind = node.get("kind", "")
        if kind == "TranslationUnit" or kind == "Compound" or kind == "Decl":
            return self.parse_children(node)
        if kind == "Function" or kind == "CXXMethod":

            functionName = node.get("detail", "")
            arcana = node.get("arcana", "")
            line, column = self.getLineColumn(node)
            
            # if "implicit" in arcana:
            #     return []
            
            functionSignature = arcana.split("'")[1]
            return [{
                "type":"function",
                "name":functionName,
                "detail":functionSignature,
                "children" :self.parse_children(node),
                "line":line, 
                "column":column
            }]
        if kind == "Var" or kind == "Field":
            varname = node.get("detail", "")
            vartype = node.get("arcana", "").split("'")[1]
            line, column = self.getLineColumn(node)
            return [{
                "type":"variable",
                "name":varname,
                "detail":vartype,
                "line":line, 
                "column":column
            }]
        if kind == "Return":
            line, column = self.getLineColumn(node)
            return [{
                "type" : "return",
                "name" : "return",
                "detail" : "",
                "line":line, 
                "column":column
            }]
        if kind == "CXXRecord":
            name = node.get("detail", "");
            line, column = self.getLineColumn(node)
            return [{
                "type" : "class",
                "name":name,
                "detail" :"class/struct",
                "children":self.parse_children(node),
                "line":line, 
                "column":column
            }]
        return []
    