"""Тести ЛР7: pipeline, partial, operator, singledispatch, total_ordering."""

from __future__ import annotations

import io
import json
from copy import deepcopy
from functools import partial, reduce
from operator import itemgetter, mul
from pathlib import Path
from typing import Any

import pytest

import core
from loaders import load_students
from models import Box, StudentRank

DATA = Path(__file__).resolve().parent.parent
RAW: list[dict[str, Any]] = [
    {"name": "  ALICE  ", "age": "19", "group": "fep-23", "score": "8.5"},
    {"name": "bob", "age": "17", "group": "FeP-23", "score": "9.1"},
    {"name": "Carol", "age": "21", "group": "fei-22", "score": "7.0"},
    {"name": "denis", "age": "20", "group": "FeP-23", "score": "9.3"},
]
EXPECTED_TOP2 = [
    {"name": "Denis", "age": 20, "group": "FEP-23", "score": 9.3},
    {"name": "Alice", "age": 19, "group": "FEP-23", "score": 8.5},
]


# ---------- pipeline / reduce ----------


def test_pipeline_order() -> None:
    def inc(x: int) -> int:
        return x + 1

    def dbl(x: int) -> int:
        return x * 2

    assert core.pipeline(3, inc, dbl, inc) == 9  # ((3+1)*2)+1
    assert core.pipeline(5) == 5


def test_reduce_with_initial_value() -> None:
    assert reduce(mul, [], 1) == 1
    assert core.total_score([]) == 0.0


# ---------- partial ----------


def test_partial_filters() -> None:
    assert core.is_adult({"age": 18}) and not core.is_adult({"age": 17})
    over_21 = partial(core.at_least, 21, itemgetter("age"))
    assert [r["age"] for r in filter(over_21, [{"age": 20}, {"age": 21}])] == [21]


def test_mapf_filt_top_n() -> None:
    assert list(core.mapf(lambda x: x * 2)([1, 2])) == [2, 4]
    assert list(core.filt(lambda x: x > 1)([1, 2, 3])) == [2, 3]
    assert core.top_n(2)(iter(range(10))) == [0, 1]


# ---------- конвеєр варіанта ----------


def test_normalize() -> None:
    assert core.normalize(RAW[0]) == {"name": "Alice", "age": 19, "group": "FEP-23", "score": 8.5}


def test_clean_and_rank_top_and_no_mutation() -> None:
    raw = deepcopy(RAW)
    assert core.clean_and_rank(raw, top=2) == EXPECTED_TOP2
    assert raw == RAW  # вхід не змінено


def test_sort_score_desc_then_name_asc() -> None:
    rows = [
        {"name": "zed", "age": 20, "group": "a", "score": 8},
        {"name": "amy", "age": 20, "group": "a", "score": 8},
        {"name": "kim", "age": 20, "group": "a", "score": 9},
    ]
    assert [s["name"] for s in core.clean_and_rank(rows, top=5)] == ["Kim", "Amy", "Zed"]


def test_min_age_and_empty() -> None:
    assert [s["name"] for s in core.clean_and_rank(RAW, top=5, min_age=21)] == ["Carol"]
    assert core.clean_and_rank([], top=3) == []
    assert core.clean_and_rank(RAW, top=0) == []


def test_group_stats() -> None:
    stats = core.group_stats(core.clean_and_rank(DATA / "sample_data.json", top=100))
    assert stats["FEI-22"][0] == 2 and stats["FEI-22"][1] == pytest.approx(7.75)
    count, avg = stats["FEP-23"]
    assert count == 3 and avg == pytest.approx((8.5 + 9.3 + 6.4) / 3)


# ---------- singledispatch ----------


def test_load_from_all_sources(tmp_path: Path) -> None:
    json_text = json.dumps(RAW)
    json_file = tmp_path / "students.json"
    json_file.write_text(json_text, encoding="utf-8")

    expected = core.clean_and_rank(RAW, top=10)
    with json_file.open(encoding="utf-8") as fh:
        from_file = core.clean_and_rank(fh, top=10)

    assert core.clean_and_rank(json_text, top=10) == expected  # JSON-рядок
    assert core.clean_and_rank(str(json_file), top=10) == expected  # шлях str
    assert core.clean_and_rank(json_file, top=10) == expected  # Path
    assert from_file == expected  # відкритий файл
    assert core.clean_and_rank(tuple(RAW), top=10) == expected  # готова колекція


def test_json_and_csv_give_same_result() -> None:
    from_json = core.clean_and_rank(DATA / "sample_data.json", top=10)
    from_csv = core.clean_and_rank(str(DATA / "sample_data.csv"), top=10)
    with (DATA / "sample_data.csv").open(encoding="utf-8") as fh:
        from_csv_file = core.clean_and_rank(fh, top=10)
    assert from_json == from_csv == from_csv_file
    assert [s["name"] for s in from_json[:3]] == ["Denis", "Alice", "Eva"]


def test_load_csv_text_and_stringio() -> None:
    text = "name,age,group,score\nbob,20,g,9\n"
    assert load_students(text) == [{"name": "bob", "age": "20", "group": "g", "score": "9"}]
    assert load_students(io.StringIO(json.dumps(RAW))) == RAW


def test_load_errors() -> None:
    with pytest.raises(TypeError):
        load_students(42)
    with pytest.raises(ValueError):
        load_students([1, 2, 3])
    with pytest.raises(ValueError):
        load_students(Path("data.xml"))


# ---------- operator ----------


def test_itemgetter_multi_key() -> None:
    rows = [{"a": 1, "b": 2}, {"a": 1, "b": 1}, {"a": 0, "b": 9}]
    assert sorted(rows, key=itemgetter("a", "b")) == [
        {"a": 0, "b": 9},
        {"a": 1, "b": 1},
        {"a": 1, "b": 2},
    ]


def test_methodcaller_and_attrgetter() -> None:
    raw_name = "  aLiCe "
    assert core.title(core.strip(raw_name)) == "Alice"
    ranks = core.to_ranks(core.clean_and_rank(RAW, top=10))
    assert [r.name for r in core.youngest_first(ranks)] == ["Alice", "Denis", "Carol"]


def test_sort_products() -> None:
    products = [
        {"category": "b", "price": 5, "name": "x"},
        {"category": "a", "price": 1, "name": "z"},
        {"category": "a", "price": 3, "name": "y"},
        {"category": "a", "price": 3, "name": "b"},
    ]
    assert [p["name"] for p in core.sort_products(products)] == ["b", "y", "z", "x"]


# ---------- total_ordering ----------


def test_student_rank_all_comparisons() -> None:
    best = StudentRank("Denis", 20, "FEP-23", 9.3)
    alice = StudentRank("Alice", 19, "FEP-23", 8.5)
    eva = StudentRank("Eva", 22, "FEI-22", 8.5)
    assert best < alice < eva  # менше = вище в рейтингу
    assert eva > alice and alice <= alice and eva >= best
    assert alice != eva and alice == StudentRank("Alice", 19, "FEP-23", 8.5)
    assert sorted([eva, alice, best]) == [best, alice, eva]
    assert min([eva, best, alice]) is best
    assert len({alice, StudentRank("Alice", 19, "FEP-23", 8.5)}) == 1


def test_comparisons_with_other_types_return_notimplemented() -> None:
    alice = StudentRank("Alice", 19, "FEP-23", 8.5)
    assert alice.__eq__("Alice") is NotImplemented
    assert alice.__lt__(5) is NotImplemented
    assert alice != "Alice"
    with pytest.raises(TypeError):
        _ = alice < 5


def test_box_ordering() -> None:
    small, flat, cube = Box(1, 1, 1), Box(1, 4, 2), Box(2, 2, 2)
    # cube і flat: об'єм 8 == 8, площа грані 4 == 4 -> вирішує w (1 < 2)
    assert sorted([cube, flat, small]) == [small, flat, cube]
    assert flat <= cube and cube >= flat and small < flat and cube > small
    assert Box(2, 2, 2) == cube and Box(1, 2, 3) != Box(3, 2, 1)
    assert Box(1, 1, 1).__lt__("x") is NotImplemented
