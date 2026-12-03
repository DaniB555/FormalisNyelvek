import re
from .tokens import (
    Token, NUMBER, STRING, KEYWORD, OP, PUNCT, EOF, KEYWORDS
)
from .errors import LexerError

# A token minták sorrendben (az első illeszkedő nyer)
TOKEN_SPECS = [
    ("NUMBER",  r"\d+(\.\d+)?"),
    ("STRING",  r'"[^"]*"'),
    ("ID",      r"[A-Za-z_][A-Za-z0-9_]*"),
    ("OP",      r"==|>|<"),
    ("PUNCT",   r"[{}\(\)\[\],]"),
    ("SKIP",    r"[ \t\r\n]+"),
    ("COMMENT", r"#[^\n]*"),
    ("MISMATCH", r"."),
]

MASTER_RE = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPECS))


class Lexer:
    def __init__(self, source):
        self.source = source
        self.line = 1
        self.col = 1

    def tokenize(self):
        tokens = []
        pos = 0
        while pos < len(self.source):
            m = MASTER_RE.match(self.source, pos)
            if not m:
                raise LexerError(
                    f"Ismeretlen karakter: {self.source[pos]!r}",
                    self.line, self.col
                )
            kind = m.lastgroup
            text = m.group()
            start_line, start_col = self.line, self.col

            # sor/oszlop frissítése
            newlines = text.count("\n")
            if newlines:
                self.line += newlines
                self.col = len(text) - text.rfind("\n")
            else:
                self.col += len(text)

            pos = m.end()

            if kind == "SKIP" or kind == "COMMENT":
                continue
            if kind == "MISMATCH":
                raise LexerError(f"Ismeretlen karakter: {text!r}", start_line, start_col)
            if kind == "ID":
                if text in KEYWORDS:
                    tokens.append(Token(KEYWORD, text, start_line, start_col))
                else:
                    raise LexerError(
                        f"Ismeretlen azonosító: {text!r} (kulcsszóra számítottam)",
                        start_line, start_col
                    )
            elif kind == "NUMBER":
                tokens.append(Token(NUMBER, text, start_line, start_col))
            elif kind == "STRING":
                tokens.append(Token(STRING, text[1:-1], start_line, start_col))  # idézőjel nélkül
            elif kind == "OP":
                tokens.append(Token(OP, text, start_line, start_col))
            elif kind == "PUNCT":
                tokens.append(Token(PUNCT, text, start_line, start_col))

        tokens.append(Token(EOF, "", self.line, self.col))
        return tokens