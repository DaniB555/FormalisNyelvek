from .tokens import (
    Token, NUMBER, STRING, KEYWORD, OP, PUNCT, EOF
)
from .errors import ParserError
from . import ast_node as A


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # --- segédek ---

    def peek(self, offset=0):
        return self.tokens[self.pos + offset]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def check(self, type_, value=None):
        tok = self.peek()
        if tok.type != type_:
            return False
        if value is not None and tok.value != value:
            return False
        return True

    def match(self, type_, value=None):
        if self.check(type_, value):
            return self.advance()
        return None

    def expect(self, type_, value=None):
        tok = self.peek()
        if not self.check(type_, value):
            expected = value if value else type_
            raise ParserError(
                f"Vártam: {expected!r}, kaptam: {tok.value!r}",
                tok.line, tok.col
            )
        return self.advance()

    # --- belépési pont ---

    def parse(self):
        stmts = []
        while not self.check(EOF):
            stmts.append(self.parse_stmt())
        self.expect(EOF)
        return A.Program(stmts)

    # --- utasítások ---

    def parse_stmt(self):
        tok = self.peek()
        if tok.type == KEYWORD:
            if tok.value == "root":   return self.parse_root()
            if tok.value == "for":    return self.parse_foreach()
            if tok.value == "move":   return self.parse_move()
            if tok.value == "delete": return self.parse_delete()
            if tok.value == "rename": return self.parse_rename()
            if tok.value == "report": return self.parse_report()
        raise ParserError(
            f"Utasítást vártam (root/for/move/delete/rename/report), kaptam: {tok.value!r}",
            tok.line, tok.col
        )

    def parse_root(self):
        tok = self.expect(KEYWORD, "root")
        path = self.expect(STRING).value
        return A.Root(path, tok.line, tok.col)

    def parse_foreach(self):
        tok = self.expect(KEYWORD, "for")
        self.expect(KEYWORD, "each")
        self.expect(KEYWORD, "file")
        cond = None
        if self.match(KEYWORD, "where"):
            cond = self.parse_cond()
        self.expect(PUNCT, "{")
        body = []
        while not self.check(PUNCT, "}"):
            if self.check(EOF):
                raise ParserError("Lezáratlan blokk: hiányzó '}'", tok.line, tok.col)
            body.append(self.parse_stmt())
        self.expect(PUNCT, "}")
        if not body:
            raise ParserError("Üres blokk: legalább egy utasítás kell", tok.line, tok.col)
        return A.ForEach(cond, body, tok.line, tok.col)

    def parse_move(self):
        tok = self.expect(KEYWORD, "move")
        self.expect(KEYWORD, "to")
        dest = self.expect(STRING).value
        return A.Move(dest, tok.line, tok.col)

    def parse_delete(self):
        tok = self.expect(KEYWORD, "delete")
        return A.Delete(tok.line, tok.col)

    def parse_rename(self):
        tok = self.expect(KEYWORD, "rename")
        self.expect(KEYWORD, "to")
        new_name = self.expect(STRING).value
        return A.Rename(new_name, tok.line, tok.col)

    def parse_report(self):
        tok = self.expect(KEYWORD, "report")
        return A.Report(tok.line, tok.col)

    # --- feltételek (precedencia: or < and < atom) ---

    def parse_cond(self):
        return self.parse_cond_or()

    def parse_cond_or(self):
        left = self.parse_cond_and()
        while self.match(KEYWORD, "or"):
            right = self.parse_cond_and()
            left = A.CondOr(left, right)
        return left

    def parse_cond_and(self):
        left = self.parse_cond_atom()
        while self.match(KEYWORD, "and"):
            right = self.parse_cond_atom()
            left = A.CondAnd(left, right)
        return left

    def parse_cond_atom(self):
        tok = self.peek()
        if tok.type == KEYWORD and tok.value == "ext":
            self.advance()
            if self.match(OP, "=="):
                val = self.expect(STRING).value
                return A.ExtEq(val, tok.line, tok.col)
            if self.match(KEYWORD, "in"):
                self.expect(PUNCT, "[")
                values = []
                if not self.check(PUNCT, "]"):
                    values.append(self.expect(STRING).value)
                    while self.match(PUNCT, ","):
                        values.append(self.expect(STRING).value)
                self.expect(PUNCT, "]")
                return A.ExtIn(values, tok.line, tok.col)
            raise ParserError("Vártam: '==' vagy 'in' az 'ext' után", tok.line, tok.col)

        if tok.type == KEYWORD and tok.value == "name":
            self.advance()
            self.expect(KEYWORD, "contains")
            text = self.expect(STRING).value
            return A.NameContains(text, tok.line, tok.col)

        if tok.type == KEYWORD and tok.value == "size":
            self.advance()
            op_tok = self.peek()
            if op_tok.type != OP or op_tok.value not in (">", "<"):
                raise ParserError("Vártam: '>' vagy '<' a 'size' után", op_tok.line, op_tok.col)
            self.advance()
            num = self.expect(NUMBER)
            unit = self.expect(KEYWORD)
            if unit.value not in ("KB", "MB", "GB", "TB"):
                raise ParserError(
                    f"Érvénytelen mértékegység: {unit.value!r} (KB/MB/GB/TB)",
                    unit.line, unit.col
                )
            return A.SizeCmp(op_tok.value, float(num.value), unit.value, tok.line, tok.col)

        raise ParserError(
            f"Feltételt vártam (ext/name/size), kaptam: {tok.value!r}",
            tok.line, tok.col
        )