"""Предметні класи ЛР7 з @functools.total_ordering."""

from __future__ import annotations

from dataclasses import dataclass
from functools import total_ordering


@total_ordering
@dataclass(frozen=True, slots=True, eq=False)
class StudentRank:
    """Позиція в рейтингу.

    Порядок як у «місцях»: менший = вищий у рейтингу.
    Спершу більший score, при рівності — ім'я за алфавітом, далі молодший вік.
    Тож sorted(ranks) одразу дає рейтинг: score ↓, name ↑.
    """

    name: str
    age: int
    group: str
    score: float

    def _key(self) -> tuple[float, str, int]:
        return (-self.score, self.name, self.age)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, StudentRank):
            return NotImplemented
        return self._key() == other._key() and self.group == other.group

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, StudentRank):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        return hash((self._key(), self.group))


@total_ordering
@dataclass(frozen=True, slots=True, eq=False)
class Box:
    """Коробка: порядок за об'ємом, потім за площею фронтальної грані (w*h), потім за w."""

    w: float
    h: float
    d: float

    @property
    def volume(self) -> float:
        return self.w * self.h * self.d

    def _key(self) -> tuple[float, float, float]:
        return (self.volume, self.w * self.h, self.w)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Box):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Box):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        return hash(self._key())
