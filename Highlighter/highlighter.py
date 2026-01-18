from PyQt5 import QtGui, QtCore
from Highlighter.color import Colors
from PyQt5.QtGui import QTextCharFormat, QColor


Styles = {
    'keyword': Colors.Blue,
    'operator': Colors.DarkMagenta,
    'brace': Colors.WashedYellow,
    'string': Colors.DarkBrown,
    'comment': Colors.DarkGray,
    'this': Colors.DarkCyan,
    'numbers': Colors.Brown,
    'classname': Colors.DarkGreen,
    'variable': Colors.DarkBlue,
    # 'header': Colors.HEADER,
}

# def set_theme(theme_name):
#     global Styles
# 
#     theme_manager = theme.ThemeManager()
#     theme_manager.set_theme(theme_name)




class cPlusPlusHighlighter(QtGui.QSyntaxHighlighter):
    keywords = [
        "cin", "cout", "endl", "std","namespace", 
    "alignas", "alignof", "and", "and_eq", "asm", "atomic_cancel", "atomic_commit", "atomic_noexcept",
    "auto", "bitand", "bitor", "bool", "break", "case", "catch", "char", "char8_t", "char16_t", "char32_t",
    "class", "compl", "concept", "const", "consteval", "constexpr", "constinit", "const_cast", "continue",
    "co_await", "co_return", "co_yield", "decltype", "default", "delete", "do", "double", "dynamic_cast",
    "else", "enum", "explicit", "export", "extern", "false", "float", "for", "friend", "goto", "if", "inline",
    "int", "long", "mutable", "new", "noexcept", "not", "not_eq", "nullptr", "operator", "or",
    "or_eq", "private", "protected", "public", "register", "reinterpret_cast", "requires", "return", "short",
    "signed", "sizeof", "static", "static_assert", "static_cast", "struct", "switch", "synchronized",
    "template", "thread_local", "throw", "true", "try", "typedef", "typeid", "typename", "union",
    "unsigned", "using", "virtual", "void", "volatile", "wchar_t", "while", "xor", "xor_eq", "string"
    ]   
    specialKeywords = ["#include", "#degine"]

    dataTypes = [
             "int", "float", "double", "char", "bool",
                "long", "short", "unsigned", "signed",
                "string", "wchar_t", "char8_t", "char16_t", "char32_t",
                "auto", "decltype", "void"
        ]

    operators = [
        "\\+", "-", "\\*", "/", "\\%", 
        "\\+\\+", "--",
        "==", "!=", "<", ">", "<=", ">=",
        "\\&\\&", "\\|\\|", "!",
        "\\&", "\\|", "\\^", "\\~", "<<", ">>",
        "=", "\\+=", "\\-=", "\\*=", "/=", "\\%=", "\\&=", "\\|=", "\\^=", "<<=", ">>=",
        "\\?", ":", "::", "\\.", "\\.\\*", "\\->", "\\->\\*"
    ]

    braces = [
    "\\{", "\\}", "\\(", "\\)", "\\[", "\\]"
    ]

    errors = []

    def __init__(self,editor, parent: QtGui.QTextDocument) -> None:
        super().__init__(parent)

        self.editor = editor
        
        # Performance optimization:
        # Instead of adding regex rules for every found variable (which leaks memory and slows down),
        # we keep sets of known identifiers and check them genericly.
        self.known_classes = set()
        self.known_vars = set()
        
        # We need to tag rules that are "definitions" so capture them into our sets
        # Format: (Regex, Index, Style, IsDefinitionType)
        # IsDefinitionType: 0=None, 1=Class, 2=Variable, 3=MultiVariable
        self.rules_data = [] 
        
        self.set_rules()
        
        self.error_format = QTextCharFormat()
        self.error_format.setUnderlineColor(QColor(255, 0, 0))
        self.error_format.setUnderlineStyle(QTextCharFormat.WaveUnderline)

        # Background highlighting
        self.highlight_timer = QtCore.QTimer()
        self.highlight_timer.timeout.connect(self.process_background_chunk)
        self.current_chunk_block = 0
        self.chunk_size = 50 # blocks per tick

    def set_rules(self):
        self.start_comment = (QtCore.QRegExp("/*"), 0, Styles['string'])
        self.end_comment = (QtCore.QRegExp("*/"), 0, Styles['string'])

        # Store logic objects here
        self.rules_data = []

        # Variable declarations
        for dataType in self.dataTypes:
            # Single var: int x;
            self.rules_data.append( (r'\b%s\b(?:\s*|(?:\s*&+\s*)|(?:\s*\[\]\s*)|(?:\s*\*+\s*))(\w+)' % dataType, 1, Styles["variable"], 2) )
            # Multi vars: int x, y, z;
            self.rules_data.append( (r'\b%s\b\s*(.*)' % dataType, 1, Styles["variable"], 3) )

        # Template/Complex types
        self.rules_data.append( (r'<\s*[\w\s<>:,]*\s*>(?:\s+|(?:\s*&+\s*)|(?:\s*\[\]\s*)|(?:\s*\*+\s*))(\w+)' , 1, Styles["variable"], 2) )
        
        # Keywords
        for keyword in self.keywords:
             self.rules_data.append( (r'\b%s\b' % keyword, 0, Styles["keyword"], 0) )
             
        # Operators
        for operator in self.operators:
            self.rules_data.append( (r'%s' % operator, 0, Styles["operator"], 0) )
            
        # Braces
        for brace in self.braces:
            self.rules_data.append( (r'%s' % brace, 0, Styles["brace"], 0) )
            
        # Specials
        self.rules_data.append( (r'%s\b' % "#include", 0, Styles['keyword'], 0) )
        for specialKeyword in self.specialKeywords:
             self.rules_data.append( (r'%s\b' % specialKeyword, 0, Styles["keyword"], 0) )

        # Semantic/Contextual
        self.rules_data.append( (r'\bthis\b', 0, Styles["this"], 0) )
        
        # Class/Struct definitions
        self.rules_data.append( (r'\bclass\b\s*(\w+)', 1, Styles['classname'], 1) )
        self.rules_data.append( (r'\bstruct\b\s*(\w+)', 1, Styles['classname'], 1) )
        
        # Numbers
        self.rules_data.append( (r'\b[+-]?[0-9]+\b', 0, Styles['numbers'], 0) )
        self.rules_data.append( (r'\b[+-]?0[xX][0-9A-Fa-f]+\b', 0, Styles['numbers'], 0) )
        self.rules_data.append( (r'\b[+-]?0[bB][01]+\b', 0, Styles['numbers'], 0) )
        self.rules_data.append( (r'\b[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?[fF]?\b', 0, Styles['numbers'], 0) )

        # Comments/Strings
        self.rules_data.append( (r'//[^\n]*', 0, Styles['comment'], 0) )
        self.rules_data.append( (r'"[^"]*"', 0, Styles['string'], 0) )
        self.rules_data.append( (r"'[^']'", 0, Styles['string'], 0) )
        
        self.rules_data.append( (r'%s\s*<(.+)>'%"#include", 1, Styles['string'], 0) )

        # Compile regexes once
        # self.rules will match the structure needed for highlightBlock loop (expression, index, style, definition_type)
        self.rules = [(QtCore.QRegExp(r[0]), r[1], r[2], r[3]) for r in self.rules_data]
        
        # Generic identifier matcher (scan for words)
        self.identifier_regex = QtCore.QRegExp(r'\b[a-zA-Z_]\w*\b')

    def highlightBlock(self, text):
        
        # 1. Generic Identifier Scan (Highlight known classes/vars)
        # We do this FIRST so that specific keywords/rules can overwrite it if necessary
        # (or conversely, if we want vars to override keywords - usually keywords win)
        # It's safer to do this first, then let the strong rules overlap.
        
        index = self.identifier_regex.indexIn(text)
        while index >= 0:
            length = self.identifier_regex.matchedLength()
            word = text[index:index+length]
            
            if word in self.known_classes:
                self.setFormat(index, length, Styles['classname'])
            elif word in self.known_vars:
                # Ensure we don't accidentally highlight specific keywords as vars if there's overlap
                # (though keywords set should handle that)
                if word not in self.keywords:
                    self.setFormat(index, length, Styles['variable'])
                    
            index = self.identifier_regex.indexIn(text, index + length)

        # 2. Main Rules Execution
        for expression, nr, fmt, def_type in self.rules:
            index = expression.indexIn(text, 0)
            while index >= 0:
                # Capture logic for definitions
                match_pos = expression.pos(nr) 
                
                # Careful: 'index' is start of whole match, but we want to highlight and capture 'nr' group
                # But 'indexIn' sets the expression state for 'cap' etc.
                
                if match_pos >= 0:
                     # Re-verify length from capture because regex logic is tricky
                     captured = expression.cap(nr)
                     match_len = len(captured)
                     self.setFormat(match_pos, match_len, fmt)
                     
                     # 3. Harvest Definitions
                     if def_type > 0:
                         if def_type == 1: # Class
                             self.known_classes.add(captured)
                         elif def_type == 2: # Single Var
                             self.known_vars.add(captured)
                         elif def_type == 3: # Multi Var
                             self._parse_multi_vars(captured)
                
                # We move past the WHOLE match (index + matchedLength), not just the capture group
                index = expression.indexIn(text, index + expression.matchedLength())

        # 4. Error Highlighting
        block_num = self.currentBlock().blockNumber()
        for error in self.errors:
            if error.line == block_num:
                 start = max(0, error.column_start)
                 length = error.column_end - error.column_start
                 if start < len(text):
                     self.setFormat(start, length, self.error_format)

        self.setCurrentBlockState(0)
        self.multilineComments(text)

    def _parse_multi_vars(self, captured_text):
        for word in captured_text.split(","):
            word = word.strip(" *&;>")
            if "[" in word: word = word.split("[")[0]
            if "(" in word: word = word.split("(")[0]
            if "{" in word: word = word.split("{")[0]
            if word:
                 self.known_vars.add(word)

    def get_last_block(self):
        first_visible_block = self.editor.text_edit.firstVisibleBlock()
        viewport = self.editor.text_edit.viewport()

        last_block = first_visible_block
        block = first_visible_block
        while block.isValid():
            block_geometry = self.editor.text_edit.blockBoundingGeometry(block)
            block_position = self.editor.text_edit.contentOffset().y() + block_geometry.translated(self.editor.text_edit.contentOffset()).top()
            if block_position > viewport.height():
                break
            last_block = block
            block = block.next()
        return last_block

    def rehighlight(self, all = False):
        self.highlight_timer.stop()
        
        if all:
            self.current_chunk_block = 0
            self.highlight_timer.start(10) # 10ms interval
            return

        # Visible only first
        first_visible = self.editor.text_edit.firstVisibleBlock()
        last_visible = self.get_last_block()
        
        # Highlight visible immediately
        block = first_visible
        while block.isValid() and block.blockNumber() <= last_visible.blockNumber():
            self.rehighlightBlock(block)
            block = block.next()
            
        # Schedule the rest
        # We start from 0 to cover everything eventually
        self.current_chunk_block = 0
        self.highlight_timer.start(20) # 20ms interval
        
    def process_background_chunk(self):
        doc = self.editor.text_edit.document()
        total_blocks = doc.blockCount()
        
        if self.current_chunk_block >= total_blocks:
            self.highlight_timer.stop()
            return
            
        end_block = min(self.current_chunk_block + self.chunk_size, total_blocks)
        
        for i in range(self.current_chunk_block, end_block):
            block = doc.findBlockByNumber(i)
            if block.isValid():
                self.rehighlightBlock(block)
                
        self.current_chunk_block = end_block

    def multilineComments(self, text):
        startDelimiter = QtCore.QRegExp(r'/\*')
        endDelimiter = QtCore.QRegExp(r'\*/')
        if self.previousBlockState() == 1:
            start = 0
            add = 0
        else:
            start = startDelimiter.indexIn(text)
            add = startDelimiter.matchedLength()
        while start >= 0 :
            end = endDelimiter.indexIn(text, start + add)

            if end >= add:
                self.setCurrentBlockState(0)
                length = end - start + add + endDelimiter.matchedLength()
            else:
                self.setCurrentBlockState(1)
                length = len(text) - start + add
            self.setFormat(start, length, Styles['comment'])
            start = startDelimiter.indexIn(text, start + length)
