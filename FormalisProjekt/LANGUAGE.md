# FileBot nyelv specifikáció

## Cél
Fájlok válogatása, mozgatása, átnevezése és törlése szabályok alapján,
szimulált fájlrendszeren. A program szöveges riportot készít a műveletekről.

## Kulcsszavak
root, for, each, file, where, and, or, ext, in, name, contains,
size, move, to, delete, rename, report, KB, MB, GB

## Tokenek
- NUMBER:  `\d+(\.\d+)?`
- STRING:  `"[^"]*"`
- KEYWORD: a fenti kulcsszavak
- OP:      `==`, `>`, `<`
- PUNCT:   `{ } ( ) [ ] ,`
- COMMENT: `# ... sor végéig`
- SKIP:    szóköz, tab, újsor

## Grammatika (12 szabály)

program     → stmt+ EOF
stmt        → rootDecl | forEach | moveStmt | deleteStmt | renameStmt | reportStmt
rootDecl    → "root" STRING
forEach     → "for" "each" "file" ("where" cond)? "{" stmt+ "}"
cond        → condOr
condOr      → condAnd ("or" condAnd)*
condAnd     → condAtom ("and" condAtom)*
condAtom    → "ext" ( "==" STRING | "in" "[" STRING ("," STRING)* "]" )
            | "name" "contains" STRING
            | "size" (">" | "<") NUMBER unit
moveStmt    → "move" "to" STRING
deleteStmt  → "delete"
renameStmt  → "rename" "to" STRING
reportStmt  → "report"
unit        → "KB" | "MB" | "GB"

## Kötelező szerkezetek leképezése
- Szekvencia:   stmt+ (utasítások egymás után)
- Választás:    condAtom alternatívái (ext ==, ext in, name contains, size >)
                és stmt alternatívái (root, for, move, delete, rename, report)
- Ismétlés:     for each ... { stmt+ }, illetve [STRING, STRING, ...] lista
- Opcionális:   "where" cond elhagyható → minden fájlra vonatkozik
- Összetett:    forEach blokk tartalmazhat további forEach-et (rekurzív)

## Szemantikai szabályok
1. `root` pontosan egyszer szerepel, és az első utasítás.
2. `move to "X"` esetén X létezzen a szimulált fájlrendszerben.
3. `rename to "X"` esetén X ne ütközzön meglévő fájlnévvel.
4. `size > N UNIT` esetén UNIT ∈ {KB, MB, GB}.
5. `ext in []` üres lista → hiba.

## Példa helyes bemenet
root "C:/Letöltések"

for each file where ext in [".jpg", ".png"] {
move to "C:/Kepek"
}

for each file where ext == ".pdf" and size > 1MB {
move to "C:/Dokumentumok"
}

report


## Példa hibás bemenet
for each file {
move to "C:/X"
}
→ szemantikai hiba: hiányzó `root` deklaráció (1. sor)

