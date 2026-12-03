import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).parent.parent))

from filebot.lexer import Lexer
from filebot.parser import Parser
from filebot.semantic import SemanticChecker
from filebot.interpreter import Interpreter
from filebot.errors import FileBotError

SIM_FILES = {
    "foto1.jpg":  {"size_mb": 2.5, "ext": ".jpg"},
    "foto2.png":  {"size_mb": 1.2, "ext": ".png"},
    "konyv.pdf":  {"size_mb": 5.0, "ext": ".pdf"},
    "temp.txt":   {"size_mb": 0.1, "ext": ".txt"},
}
SIM_DIRS = {"C:/Letöltések", "C:/Kepek", "C:/Dokumentumok", "C:/X"}


def run(src, files=None, dirs=None):
    """Visszaad: (siker: bool, üzenet: str)"""
    files = files or SIM_FILES
    dirs = dirs or SIM_DIRS
    try:
        tokens = Lexer(src).tokenize()
        ast = Parser(tokens).parse()
    except FileBotError as e:
        return False, f"SZINTAKTIKAI: {e}"
    checker = SemanticChecker(dirs, files.keys())
    errs = checker.check(ast)
    if errs:
        return False, "SZEMANTIKAI: " + " | ".join(str(e) for e in errs)
    interp = Interpreter(files, dirs)
    log = interp.run(ast)
    return True, " | ".join(log)


# --- 10 helyes teszt ---

VALID = [
    (1,  'root "C:/Letöltések"', "ROOT"),
    (2,  'root "C:/Letöltések"\nreport', "REPORT"),
    (3,  'root "C:/Letöltések"\nfor each file where ext == ".jpg" {\n move to "C:/Kepek"\n}',
         "MOVE foto1.jpg"),
    (4,  'root "C:/Letöltések"\nfor each file where ext in [".jpg", ".png"] {\n move to "C:/Kepek"\n}\nreport',
         "mozgatás=2"),
    (5,  'root "C:/Letöltések"\nfor each file where name contains "temp" {\n delete\n}',
         "DELETE temp.txt"),
    (6,  'root "C:/Letöltések"\nfor each file where size > 1MB {\n move to "C:/Kepek"\n}',
         "MOVE"),
    (7,  'root "C:/Letöltések"\nfor each file where ext == ".pdf" and size > 1MB {\n move to "C:/Dokumentumok"\n}',
         "konyv.pdf"),
    (8,  'root "C:/Letöltések"\nfor each file where ext == ".pdf" or ext == ".jpg" {\n move to "C:/Kepek"\n}',
         "MOVE"),
    (9,  'root "C:/Letöltések"\nfor each file {\n rename to "uj.txt"\n}\nfor each file where ext == ".txt" {\n delete\n}',
         "RENAME"),
    (10, 'root "C:/Letöltések"\nfor each file where ext == ".jpg" {\n for each file where name contains "foto1" {\n  delete\n }\n}',
         "DELETE foto1.jpg"),
]

# --- 10 hibás teszt ---

INVALID = [
    (11, '', "SZEMANTIKAI"),                                  # hiányzó root
    (12, 'root "C:/X"\nroot "C:/Y"', "SZEMANTIKAI"),          # dupla root
    (13, 'report\nroot "C:/X"', "SZEMANTIKAI"),               # root nem első
    (14, 'root "C:/X"\nmov "Y"', "SZINTAKTIKAI"),             # ismeretlen kulcsszó
    (15, 'root "C:/X"\nfor each file {\n move to "C:/X"', "SZINTAKTIKAI"),  # hiányzó }
    (16, 'root "C:/X', "SZINTAKTIKAI"),                       # lezáratlan string
    (17, 'root "C:/X"\nfor each file where size > 1TB {\n move to "C:/X"\n}', "SZINTAKTIKAI"),  # rossz unit
    (18, 'root "C:/X"\nfor each file where ext in [] {\n move to "C:/X"\n}', "SZEMANTIKAI"),    # üres lista
    (19, 'root "C:/X"\nfor each file where ext == ".jpg" {\n move to "C:/NemLetezik"\n}', "SZEMANTIKAI"),  # ismeretlen mappa
    (20, 'root "C:/X"\nfor each file where ext == ".jpg" {\n rename to "foto2.png"\n}', "SZEMANTIKAI"),      # ütköző név
]


def main():
    passed = 0
    total = 0
    print("=== HELYES TESZTEK ===")
    for tid, src, expected_frag in VALID:
        total += 1
        ok, msg = run(src)
        hit = ok and expected_frag.lower() in msg.lower()
        if hit:
            passed += 1
            print(f"[OK]   #{tid}: {msg[:70]}")
        else:
            print(f"[FAIL] #{tid}: vártam {expected_frag!r}, kaptam: {msg[:70]}")

    print("\n=== HIBÁS TESZTEK ===")
    for tid, src, expected_type in INVALID:
        total += 1
        ok, msg = run(src)
        hit = (not ok) and expected_type in msg
        if hit:
            passed += 1
            print(f"[OK]   #{tid}: {msg[:70]}")
        else:
            print(f"[FAIL] #{tid}: vártam {expected_type!r}, kaptam: {msg[:70]}")

    print(f"\nEREDMÉNY: {passed}/{total}")


if __name__ == "__main__":
    main()