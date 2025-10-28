# ---------------------------
# Lexer (merged version)
# ---------------------------

import re
from collections import namedtuple

# Token structure
Token = namedtuple("Token", ["type", "value", "line", "col"])

# ---------------------------
# Token Specification
# ---------------------------
TOKEN_SPEC = [
    ("NUMBER",   r"\d+(\.\d+)?"),                   # Integer or decimal number
    ("STRING",   r'"([^"\\]|\\.)*"'),               # String literal
    ("NAME",     r"[A-Za-z_][A-Za-z0-9_]*"),        # Identifier or keyword
    ("OP",       r"==|!=|<=|>=|&&|\|\||[+\-*/%<>=!]|;|,"),  # Operators and punctuation
    ("LPAREN",   r"\("),
    ("RPAREN",   r"\)"),
    ("LBRACE",   r"\{"),
    ("RBRACE",   r"\}"),
    ("SKIP",     r"[ \t]+"),                        # Skip spaces/tabs
    ("NEWLINE",  r"\n"),                            # Line breaks
    ("MISMATCH", r"."),                             # Anything unexpected
]

# Compile into one master regex
MASTER_RE = re.compile("|".join("(?P<%s>%s)" % pair for pair in TOKEN_SPEC))

# ---------------------------
# Keywords
# ---------------------------
# Includes base and extended keywords
KEYWORDS = {
    "var", "if", "else", "while", "print",
    "true", "false", "null",
    "function", "return"
}

# ---------------------------
# Lexer Function
# ---------------------------
def lex(src):
    """Tokenize MiniJS source code into Token(type, value, line, col)."""
    line = 1
    col = 1
    pos = 0
    tokens = []

    for mo in MASTER_RE.finditer(src):
        kind = mo.lastgroup
        text = mo.group(kind)

        if kind == "NUMBER":
            # Convert numeric value
            val = float(text) if "." in text else int(text)
            tokens.append(Token("NUMBER", val, line, col))

        elif kind == "STRING":
            # Remove quotes and decode escape sequences
            s = text[1:-1]
            s = s.encode("utf-8").decode("unicode_escape")
            tokens.append(Token("STRING", s, line, col))

        elif kind == "NAME":
            # Check if it's a keyword
            if text in KEYWORDS:
                tokens.append(Token(text.upper(), text, line, col))
            else:
                tokens.append(Token("NAME", text, line, col))

        elif kind == "OP":
            tokens.append(Token("OP", text, line, col))

        elif kind in ("LPAREN", "RPAREN", "LBRACE", "RBRACE"):
            tokens.append(Token(kind, text, line, col))

        elif kind == "NEWLINE":
            line += 1
            col = 0
            tokens.append(Token("NEWLINE", text, line, col))

        elif kind == "SKIP":
            pass  # Ignore whitespace

        elif kind == "MISMATCH":
            raise SyntaxError(f"Unexpected character {text!r} at {line}:{col}")

        # Update positions
        pos = mo.end()
        col += mo.end() - mo.start()

    # Append EOF token
    tokens.append(Token("EOF", "", line, col))
    return tokens
