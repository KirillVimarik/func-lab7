"""Конвеєр ЛР7, варіант 1: рейтинг студентів на partial + reduce + operator."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from functools import partial, reduce
from itertools import islice
from operator import attrgetter, itemgetter, methodcaller
from typing import Any, TypedDict

from loaders import load_students
from models import StudentRank


class Student(TypedDict):
    name: str
    age: int
    group: str
    score: float


# ---------- універсальні цеглини ----------


def pipeline(value: Any, *funcs: Callable[[Any], Any]) -> Any:
    """Пропускає значення крізь функції зліва направо (functools.reduce)."""
    return reduce(lambda acc, f: f(acc), funcs, value)


def mapf(fn: Callable[[Any], Any]) -> Callable[[Iterable[Any]], Iterator[Any]]:
    return partial(map, fn)


def filt(pred: Callable[[Any], bool]) -> Callable[[Iterable[Any]], Iterator[Any]]:
    return partial(filter, pred)


def top_n(n: int) -> Callable[[Iterable[Any]], list[Any]]:
    return lambda it: list(islice(it, n))


# ---------- operator-гетери ----------

get_name, get_age, get_group, get_score = (
    itemgetter("name"),
    itemgetter("age"),
    itemgetter("group"),
    itemgetter("score"),
)
strip, title, upper = methodcaller("strip"), methodcaller("title"), methodcaller("upper")


def normalize(row: dict[str, Any]) -> Student:
    """Обрізання пробілів, Title Case для імені, коректні типи. Повертає НОВИЙ dict."""
    return {
        "name": title(strip(str(get_name(row)))),
        "age": int(get_age(row)),
        "group": upper(strip(str(get_group(row)))),
        "score": float(get_score(row)),
    }


def at_least(min_value: float, key: Callable[[Any], Any], row: Any) -> bool:
    return bool(key(row) >= min_value)


# partial фіксує параметри фільтра: «повнолітні» = age >= 18
is_adult = partial(at_least, 18, get_age)

# Сортування score ↓, name ↑: два стабільні проходи sorted із itemgetter.
sort_by_name = partial(sorted, key=get_name)
sort_by_score_desc = partial(sorted, key=get_score, reverse=True)


def rank_students(students: Iterable[dict[str, Any]], top: int, min_age: int = 18) -> list[Student]:
    """normalize -> фільтр за віком -> name ↑ -> score ↓ (стабільно) -> Top-N."""
    adult = is_adult if min_age == 18 else partial(at_least, min_age, get_age)
    result: list[Student] = pipeline(
        students,
        mapf(normalize),
        filt(adult),
        sort_by_name,
        sort_by_score_desc,
        top_n(top),
    )
    return result


def clean_and_rank(src: Any, top: int = 3, min_age: int = 18) -> list[Student]:
    """Головна функція варіанта: будь-яке джерело -> load_students -> рейтинг Top-N."""
    return rank_students(load_students(src), top, min_age)


def to_ranks(students: Iterable[Student]) -> list[StudentRank]:
    return [StudentRank(s["name"], s["age"], s["group"], s["score"]) for s in students]


# ---------- reduce-агрегації ----------


def group_stats(students: Iterable[Student]) -> dict[str, tuple[int, float]]:
    """{group: (кількість, середній бал)} — reduce з поверненням нового dict на кожному кроці."""
    sums: dict[str, tuple[int, float]] = reduce(
        lambda acc, s: {
            **acc,
            s["group"]: (
                acc.get(s["group"], (0, 0.0))[0] + 1,
                acc.get(s["group"], (0, 0.0))[1] + s["score"],
            ),
        },
        students,
        {},
    )
    return {g: (n, total / n) for g, (n, total) in sorted(sums.items())}


def total_score(students: Iterable[Student]) -> float:
    return float(reduce(lambda acc, s: acc + s["score"], students, 0.0))


# ---------- додаткові приклади operator ----------


def youngest_first(ranks: Iterable[StudentRank]) -> list[StudentRank]:
    """attrgetter: сортування об'єктів за атрибутами (age, name)."""
    return sorted(ranks, key=attrgetter("age", "name"))


def sort_products(products: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """(category ↑, price ↓, name ↑): спершу за name, потім price ↓, потім category ↑."""
    result: list[dict[str, Any]] = pipeline(
        products,
        partial(sorted, key=itemgetter("name")),
        partial(sorted, key=itemgetter("price"), reverse=True),
        partial(sorted, key=itemgetter("category")),
    )
    return result
