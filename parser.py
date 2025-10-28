# ---------------------------
# Parser (Merged Version)
# ---------------------------

from lexer import lex, Token

# ---------------------------
# Parse Error
# ---------------------------
class ParseError(Exception):
    """Raised when unexpected token is encountered during parsing."""
    pass


# ---------------------------
# Parser (Recursive Descent)
# ---------------------------
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    # Utility methods -----------------------
    def cur(self):
        return self.tokens[self.i]

    def accept(self, *types):
        """Accept the current token if its type matches."""
        if self.cur().type in types:
            t = self.cur()
            self.i += 1
            return t
        return None

    def expect(self, *types):
        """Consume the current token if it matches expected type, else raise error."""
        t = self.accept(*types)
        if not t:
            raise ParseError(f"Expected {' or '.join(types)}, got {self.cur().type} at {self.cur().line}:{self.cur().col}")
        return t

    # ---------------------------------------
    # Program structure
    # ---------------------------------------
    def parse(self):
        """Parse an entire program: program -> stmt*"""
        stmts = []
        while self.cur().type != "EOF":
            if self.cur().type == "NEWLINE":
                self.i += 1
                continue
            stmts.append(self.statement())
        return ("program", stmts)

    # ---------------------------------------
    # Statements
    # ---------------------------------------
    def statement(self):
        ct = self.cur().type

        if ct == "VAR":
            return self.var_decl()
        elif ct == "IF":
            return self.if_stmt()
        elif ct == "WHILE":
            return self.while_stmt()
        elif ct == "PRINT":
            return self.print_stmt()
        elif ct == "FUNCTION":
            return self.func_decl()
        elif ct == "RETURN":
            return self.return_stmt()
        else:
            # Expression or assignment
            node = self.expr()
            # Handle assignment: name = expr
            if node[0] == "name" and self.accept("OP") and self.tokens[self.i-1].value == "=":
                value = self.expr()
                self._maybe_semicolon()
                return ("assign", node[1], value)
            else:
                self._maybe_semicolon()
                return ("expr_stmt", node)

    def _maybe_semicolon(self):
        """Optionally consume a semicolon or newline after a statement."""
        if self.accept("OP") and self.tokens[self.i-1].value == ";":
            return
        if self.cur().type == "NEWLINE":
            self.i += 1

    # ---------------------------------------
    # Specific statement types
    # ---------------------------------------
    def var_decl(self):
        """var name (= expr)?"""
        self.expect("VAR")
        name = self.expect("NAME").value
        value = ("null", None)
        if self.accept("OP") and self.tokens[self.i-1].value == "=":
            value = self.expr()
        self._maybe_semicolon()
        return ("var_decl", name, value)

    def print_stmt(self):
        """print(expr)"""
        self.expect("PRINT")
        self.expect("LPAREN")
        expr = self.expr()
        self.expect("RPAREN")
        self._maybe_semicolon()
        return ("print", expr)

    def if_stmt(self):
        """if (cond) block (else block)?"""
        self.expect("IF")
        self.expect("LPAREN")
        cond = self.expr()
        self.expect("RPAREN")
        then_block = self.block()
        else_block = None
        if self.accept("ELSE"):
            else_block = self.block()
        return ("if", cond, then_block, else_block)

    def while_stmt(self):
        """while (cond) block"""
        self.expect("WHILE")
        self.expect("LPAREN")
        cond = self.expr()
        self.expect("RPAREN")
        body = self.block()
        return ("while", cond, body)

    def func_decl(self):
        """function name(params) { block }"""
        self.expect("FUNCTION")
        name = self.expect("NAME").value
        self.expect("LPAREN")
        params = []
        if self.cur().type != "RPAREN":
            while True:
                p = self.expect("NAME").value
                params.append(p)
                if self.accept("OP") and self.tokens[self.i-1].value == ",":
                    continue
                break
        self.expect("RPAREN")
        block = self.block()
        return ("func_decl", name, params, block)

    def return_stmt(self):
        """return expr?;"""
        self.expect("RETURN")
        # empty return
        if self.cur().type == "OP" and self.cur().value == ";":
            self._maybe_semicolon()
            return ("return", ("null", None))
        expr = self.expr()
        self._maybe_semicolon()
        return ("return", expr)

    def block(self):
        """Block of statements, delimited by braces or a single statement."""
        if self.accept("LBRACE"):
            stmts = []
            while not self.accept("RBRACE"):
                if self.cur().type == "NEWLINE":
                    self.i += 1
                    continue
                stmts.append(self.statement())
            return ("block", stmts)
        else:
            stmt = self.statement()
            return ("block", [stmt])

    # ---------------------------------------
    # Expression parsing (precedence climbing)
    # ---------------------------------------
    PRECEDENCE = {
        "||": 1,
        "&&": 2,
        "==": 3, "!=": 3,
        "<": 4, ">": 4, "<=": 4, ">=": 4,
        "+": 5, "-": 5,
        "*": 6, "/": 6, "%": 6,
        "!": 7,  # unary
    }

    def expr(self):
        """Entry point for expressions."""
        return self._parse_precedence(0)

    def _parse_precedence(self, min_prec):
        """Parse expressions using precedence climbing."""
        token = self.cur()

        # Unary
        if token.type == "OP" and token.value in ("-", "!"):
            op = token.value
            self.i += 1
            right = self._parse_precedence(self.PRECEDENCE.get(op, 7))
            left = ("unary", op, right)
        else:
            left = self._parse_atom()

        # Binary
        while True:
            tok = self.cur()
            if tok.type == "OP" and tok.value in self.PRECEDENCE and self.PRECEDENCE[tok.value] >= min_prec:
                op = tok.value
                prec = self.PRECEDENCE[op]
                self.i += 1
                right = self._parse_precedence(prec + 1)
                left = ("binary", op, left, right)
            else:
                break
        return left

    # ---------------------------------------
    # Atomic expressions
    # ---------------------------------------
    def _parse_atom(self):
        t = self.cur()

        if t.type == "NUMBER":
            self.i += 1
            return ("number", t.value)
        if t.type == "STRING":
            self.i += 1
            return ("string", t.value)
        if t.type == "NAME":
            # function call or variable reference
            name = t.value
            self.i += 1
            if self.accept("LPAREN"):
                args = []
                if self.cur().type != "RPAREN":
                    while True:
                        args.append(self.expr())
                        if self.accept("OP") and self.tokens[self.i-1].value == ",":
                            continue
                        break
                self.expect("RPAREN")
                return ("call", name, args)
            return ("name", name)
        if t.type == "TRUE":
            self.i += 1
            return ("bool", True)
        if t.type == "FALSE":
            self.i += 1
            return ("bool", False)
        if t.type == "NULL":
            self.i += 1
            return ("null", None)
        if t.type == "LPAREN":
            self.i += 1
            e = self.expr()
            self.expect("RPAREN")
            return e

        raise ParseError(f"Unexpected token {t.type} ({t.value}) at {t.line}:{t.col}")
