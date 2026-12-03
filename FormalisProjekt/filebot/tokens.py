from dataclasses import dataclass

# Token típusok
NUMBER  = "NUMBER"
STRING  = "STRING"
KEYWORD = "KEYWORD"
OP      = "OP"
PUNCT   = "PUNCT"
EOF     = "EOF"

# Kulcsszavak halmaza
KEYWORDS = {
    "root", "for", "each", "file", "where", "and", "or",
    "ext", "in", "name", "contains", "size",
    "move", "to", "delete", "rename", "report",
    "KB", "MB", "GB","TB",
}


@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, {self.line}:{self.col})"