"""Точка входу лабораторної роботи №7, варіант 1: рейтинг студентів."""

from __future__ import annotations

import argparse
from pathlib import Path

from core import clean_and_rank, group_stats, to_ranks, total_score, youngest_first
from models import Box

HERE = Path(__file__).parent


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="ЛР7: рейтинг студентів")
    parser.add_argument("--data", default=str(HERE / "sample_data.json"), help="JSON або CSV")
    parser.add_argument("--top", type=int, default=3)
    args = parser.parse_args(argv)

    top = clean_and_rank(args.data, top=args.top)
    print(f"Top-{args.top} ({Path(args.data).name}):")
    for place, s in enumerate(top, start=1):
        print(f"  {place}. {s['name']:<6} {s['group']:<7} age={s['age']}  score={s['score']}")

    same_from_csv = clean_and_rank(HERE / "sample_data.csv", top=args.top)
    print("CSV дає той самий результат:", same_from_csv == top)

    everyone = clean_and_rank(args.data, top=100)
    print("\nСтатистика груп (reduce):")
    for group, (count, avg) in group_stats(everyone).items():
        print(f"  {group}: {count} студ., середній бал {avg:.2f}")
    print(f"Сума балів: {total_score(everyone):.1f}")

    ranks = to_ranks(everyone)
    print("\nStudentRank (total_ordering): найкращий =", min(ranks).name)
    print("attrgetter('age', 'name'):", [r.name for r in youngest_first(ranks)])

    boxes = [Box(2, 2, 2), Box(1, 4, 2), Box(1, 1, 1)]
    print("Box sorted:", sorted(boxes))


if __name__ == "__main__":
    main()
