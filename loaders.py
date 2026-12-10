"""Поліморфний API завантаження через @functools.singledispatch.

load_students(src) приймає:
  - JSON-рядок або CSV-текст (str);
  - шлях до .json / .csv як str або pathlib.Path;
  - відкритий текстовий файл (io.TextIOBase), JSON або CSV;
  - готову колекцію list/tuple словників.
"""

from __future__ import annotations

import csv
import io
import json
from collections.abc import Mapping
from functools import singledispatch
from pathlib import Path
from typing import Any

RawRow = dict[str, Any]


def _parse_json(text: str) -> list[RawRow]:
    data = json.loads(text)
    return _validate(data)


def _parse_csv(text: str) -> list[RawRow]:
    return [dict(row) for row in csv.DictReader(io.StringIO(text.strip()))]


def _parse_text(text: str) -> list[RawRow]:
    """JSON, якщо текст починається з '[' або '{', інакше CSV."""
    stripped = text.lstrip()
    return _parse_json(stripped) if stripped[:1] in ("[", "{") else _parse_csv(stripped)


def _read_path(path: Path) -> list[RawRow]:
    match path.suffix.lower():
        case ".json":
            return _parse_json(path.read_text(encoding="utf-8"))
        case ".csv":
            return _parse_csv(path.read_text(encoding="utf-8"))
        case _:
            raise ValueError(f"Unsupported file type: {path.suffix!r}")


def _validate(data: Any) -> list[RawRow]:
    if isinstance(data, Mapping):
        data = [data]
    if not isinstance(data, (list, tuple)) or not all(isinstance(r, Mapping) for r in data):
        raise ValueError("Expected a list of dicts")
    return [dict(r) for r in data]


@singledispatch
def load_students(src: object) -> list[RawRow]:
    """Повертає список «сирих» записів студентів."""
    raise TypeError(f"Unsupported type: {type(src)!r}")


@load_students.register
def _(src: str) -> list[RawRow]:
    s = src.strip()
    if s.startswith(("[", "{")) or "\n" in s:
        return _parse_text(s)  # сам JSON/CSV-текст
    return _read_path(Path(s))  # шлях до файлу


@load_students.register
def _(src: Path) -> list[RawRow]:
    return _read_path(src)


@load_students.register
def _(src: io.TextIOBase) -> list[RawRow]:
    name = str(getattr(src, "name", ""))
    text = src.read()
    if name.lower().endswith(".csv"):
        return _parse_csv(text)
    return _parse_text(text)


@load_students.register(list)
@load_students.register(tuple)
def _(src: list[Any] | tuple[Any, ...]) -> list[RawRow]:
    return _validate(src)
