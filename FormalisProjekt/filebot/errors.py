class FileBotError(Exception):
    """Minden FileBot hiba ősosztálya."""
    def __init__(self, message, line=None, col=None):
        self.message = message
        self.line = line
        self.col = col
        super().__init__(self.format())

    def format(self):
        loc = ""
        if self.line is not None:
            loc = f" (sor {self.line}"
            if self.col is not None:
                loc += f", oszlop {self.col}"
            loc += ")"
        return f"{self.message}{loc}"


class LexerError(FileBotError):
    """Lexikális hiba: ismeretlen karakter, lezáratlan string."""
    pass


class ParserError(FileBotError):
    """Szintaktikai hiba: nem várt token."""
    pass


class SemanticError(FileBotError):
    """Szemantikai hiba: értelmetlen, de szintaktikailag helyes program."""
    pass