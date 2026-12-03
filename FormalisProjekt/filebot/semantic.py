from . import ast_node as A
from .errors import SemanticError


class SemanticChecker:
    def __init__(self, known_dirs, known_files):
        self.known_dirs = set(known_dirs)
        self.known_files = set(known_files)
        self.errors = []

    def check(self, program: A.Program):
        self.errors = []
        # 1. root pontosan egyszer, első utasítás
        roots = [s for s in program.statements if isinstance(s, A.Root)]
        if not roots:
            self.errors.append(SemanticError(
                "Hiányzó 'root' deklaráció (a program első utasítása kell legyen)"
            ))
        elif len(roots) > 1:
            for extra in roots[1:]:
                self.errors.append(SemanticError(
                    "Több 'root' deklaráció (csak egy engedélyezett)",
                    extra.line, extra.col
                ))
        elif not isinstance(program.statements[0], A.Root):
            self.errors.append(SemanticError(
                "A 'root' deklarációnak az első utasításnak kell lennie",
                roots[0].line, roots[0].col
            ))

        # 2-3. move / rename célok ellenőrzése, rekurzívan
        for stmt in program.statements:
            self._check_stmt(stmt)

        return self.errors

    def _check_stmt(self, stmt):
        if isinstance(stmt, A.Move):
            if stmt.dest not in self.known_dirs:
                self.errors.append(SemanticError(
                    f"Ismeretlen célmappa: {stmt.dest!r}",
                    stmt.line, stmt.col
                ))
        elif isinstance(stmt, A.Rename):
            if stmt.new_name in self.known_files:
                self.errors.append(SemanticError(
                    f"Ütköző fájlnév a 'rename' során: {stmt.new_name!r}",
                    stmt.line, stmt.col
                ))
        elif isinstance(stmt, A.ForEach):
            # üres ext in [] ellenőrzés
            self._check_cond(stmt.cond)
            for child in stmt.body:
                self._check_stmt(child)

    def _check_cond(self, cond):
        if cond is None:
            return
        if isinstance(cond, A.ExtIn) and len(cond.values) == 0:
            self.errors.append(SemanticError(
                "Üres kiterjesztés-lista az 'ext in []' feltételben",
                cond.line, cond.col
            ))
        if isinstance(cond, (A.CondAnd, A.CondOr)):
            self._check_cond(cond.left)
            self._check_cond(cond.right)