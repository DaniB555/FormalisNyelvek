from . import ast_node as A


UNIT_TO_MB = {"KB": 1/1024, "MB": 1.0, "GB": 1024.0, "TB": 1024*1024}


class Interpreter:
    def __init__(self, files, dirs):
        self.files = dict(files)
        self.dirs = set(dirs)
        self.current_root = None
        self.current_file = None    
        self.log = []
        self.stats = {"move": 0, "delete": 0, "rename": 0, "error": 0}

    def run(self, program: A.Program):
        for stmt in program.statements:
            self.visit(stmt)
        return self.log

    def visit(self, node):
        method = f"visit_{type(node).__name__}"
        return getattr(self, method)(node)

    def visit_Root(self, node):
        self.current_root = node.path
        self.log.append(f"ROOT {node.path}")

    def visit_ForEach(self, node):
        for name in list(self.files.keys()):
            meta = self.files.get(name)
            if meta is None:
                continue
            if node.cond is None or self.eval_cond(node.cond, name, meta):
                # beállítjuk az aktuális fájlt, majd végrehajtjuk a blokkot
                saved = self.current_file
                self.current_file = name
                for stmt in node.body:
                    self.visit(stmt)
                self.current_file = saved

    def visit_Move(self, node):
        name = self.current_file
        if name is None or name not in self.files:
            self.stats["error"] += 1
            self.log.append(f"[HIBA] move: nincs aktuális fájl")
            return
        self.files.pop(name)
        self.log.append(f"MOVE {name} -> {node.dest}")
        self.stats["move"] += 1

    def visit_Delete(self, node):
        name = self.current_file
        if name is None or name not in self.files:
            self.stats["error"] += 1
            self.log.append(f"[HIBA] delete: nincs aktuális fájl")
            return
        self.files.pop(name)
        self.log.append(f"DELETE {name}")
        self.stats["delete"] += 1

    def visit_Rename(self, node):
        name = self.current_file
        if name is None or name not in self.files:
            self.stats["error"] += 1
            self.log.append(f"[HIBA] rename: nincs aktuális fájl")
            return
        meta = self.files.pop(name)
        self.files[node.new_name] = meta
        self.log.append(f"RENAME {name} -> {node.new_name}")
        self.stats["rename"] += 1
        # az aktuális fájl neve megváltozott
        self.current_file = node.new_name

    def visit_Report(self, node):
        self.log.append(
            f"REPORT mozgatás={self.stats['move']}, "
            f"törlés={self.stats['delete']}, "
            f"átnevezés={self.stats['rename']}, "
            f"hiba={self.stats['error']}"
        )

    def eval_cond(self, cond, name, meta):
        if isinstance(cond, A.ExtEq):
            return meta["ext"] == cond.value
        if isinstance(cond, A.ExtIn):
            return meta["ext"] in cond.values
        if isinstance(cond, A.NameContains):
            return cond.text.lower() in name.lower()
        if isinstance(cond, A.SizeCmp):
            size_mb = meta["size_mb"]
            limit_mb = cond.value * UNIT_TO_MB[cond.unit]
            if cond.op == ">":
                return size_mb > limit_mb
            if cond.op == "<":
                return size_mb < limit_mb
        if isinstance(cond, A.CondAnd):
            return self.eval_cond(cond.left, name, meta) and self.eval_cond(cond.right, name, meta)
        if isinstance(cond, A.CondOr):
            return self.eval_cond(cond.left, name, meta) or self.eval_cond(cond.right, name, meta)
        return False