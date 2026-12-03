import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from filebot.lexer import Lexer
from filebot.parser import Parser
from filebot.semantic import SemanticChecker
from filebot.interpreter import Interpreter
from filebot.errors import FileBotError


# --- szimulált fájlrendszer ---
SIM_FILES = {
    "foto1.jpg":  {"size_mb": 2.5, "ext": ".jpg"},
    "foto2.png":  {"size_mb": 1.2, "ext": ".png"},
    "konyv.pdf":  {"size_mb": 5.0, "ext": ".pdf"},
    "temp.txt":   {"size_mb": 0.1, "ext": ".txt"},
    "zene.mp3":   {"size_mb": 8.0, "ext": ".mp3"},
    "foto1.jpg": {"size_mb": 9.0, "ext": ".jpg"},
}

SIM_DIRS = {
    "C:/Letöltések",
    "C:/Kepek",
    "C:/Dokumentumok",
    "C:/Dokumentumok/Nagy",
}


def run_source(source):
    print("=" * 60)
    print("BEmenet:")
    print(source)
    print("=" * 60)

    # 1. lexer
    tokens = Lexer(source).tokenize()
    print(f"[LEXER] {len(tokens)-1} token")

    # 2. parser
    ast = Parser(tokens).parse()
    print(f"[PARSER] AST gyökér: {type(ast).__name__}, {len(ast.statements)} utasítás")

    # 3. szemantika
    checker = SemanticChecker(SIM_DIRS, SIM_FILES.keys())
    errors = checker.check(ast)
    if errors:
        print("\n[SZEMANTIKAI HIBÁK]")
        for e in errors:
            print(f"  - {e}")
        return

    # 4. interpreter
    interp = Interpreter(SIM_FILES, SIM_DIRS)
    log = interp.run(ast)
    print("\n[INTERPRETER]")
    for line in log:
        print("  " + line)


def main():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
        source = path.read_text(encoding="utf-8")
    else:
        # beépített demó
        source = '''
root "C:/Letöltések"

for each file where ext in [".jpg", ".png"] {
    move to "C:/Kepek"
}

for each file where ext == ".pdf" and size > 1MB {
    move to "C:/Dokumentumok/Nagy"
}

for each file where name contains "temp" {
    delete
}

report
'''

    try:
        run_source(source)
    except FileBotError as e:
        print(f"\n[H I B A] {e}")


if __name__ == "__main__":
    main()