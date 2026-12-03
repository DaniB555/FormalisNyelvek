from dataclasses import dataclass, field
from typing import List, Optional, Union


@dataclass
class Program:
    statements: List["Stmt"]


# --- Utasítások ---

@dataclass
class Root:
    path: str
    line: int
    col: int

@dataclass
class ForEach:
    cond: Optional["Cond"]
    body: List["Stmt"]
    line: int
    col: int

@dataclass
class Move:
    dest: str
    line: int
    col: int

@dataclass
class Delete:
    line: int
    col: int

@dataclass
class Rename:
    new_name: str
    line: int
    col: int

@dataclass
class Report:
    line: int
    col: int


# --- Feltételek ---

@dataclass
class CondAnd:
    left: "Cond"
    right: "Cond"

@dataclass
class CondOr:
    left: "Cond"
    right: "Cond"

@dataclass
class ExtEq:
    value: str
    line: int
    col: int

@dataclass
class ExtIn:
    values: List[str]
    line: int
    col: int

@dataclass
class NameContains:
    text: str
    line: int
    col: int

@dataclass
class SizeCmp:
    op: str          # ">" vagy "<"
    value: float
    unit: str        # "KB", "MB", "GB"
    line: int
    col: int


Stmt = Union[Root, ForEach, Move, Delete, Rename, Report]
Cond = Union[CondAnd, CondOr, ExtEq, ExtIn, NameContains, SizeCmp]