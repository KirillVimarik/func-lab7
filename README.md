# Лабораторна робота №7. functools та operator

**Варіант 1 — Рейтинг студентів**

Записи `name, age, group, score`. Їх треба нормалізувати, відібрати повнолітніх, відсортувати за `score ↓` та `name ↑` і отримати Top-N. Завантаження `load_students` працює для JSON/CSV/`Path`/файлу/списку через `singledispatch`. Клас `StudentRank` має `@total_ordering`.

## Структура

```
lab7/
├── main.py            # точка входу (CLI: --data, --top)
├── core.py            # pipeline, partial, operator, clean_and_rank, reduce-агрегації
├── loaders.py         # load_students на @singledispatch
├── models.py          # StudentRank і Box з @total_ordering
├── sample_data.json, sample_data.csv
├── tests/test_lab7.py
├── requirements.txt, pyproject.toml, mypy.ini, .gitignore
└── README.md
```

## Що використано

- **`pipeline(value, *funcs)`** — через `functools.reduce`.
- **`partial`**:
  - `mapf` / `filt` (`partial(map, …)`, `partial(filter, …)`);
  - фільтр `is_adult = partial(at_least, 18, get_age)`;
  - сортувальники `partial(sorted, key=itemgetter(...))`.
- **`operator`**:
  - `itemgetter` — поля словника, багатоключове сортування;
  - `methodcaller` — `strip`, `title`, `upper`;
  - `attrgetter("age", "name")` — сортування об'єктів `StudentRank`.
- **Сортування score ↓, name ↑** — два стабільні проходи `sorted`: спершу за ім'ям, потім за балом спадно.
- **`reduce`** — `group_stats` (кількість і середній бал по групах, щоразу новий dict) та `total_score`.
- **`@singledispatch load_students`** — реєстрації для:
  - `str` (JSON-рядок, CSV-текст або шлях);
  - `Path` (`.json` / `.csv`);
  - `io.TextIOBase` (відкритий файл JSON або CSV);
  - `list` / `tuple` словників.
- **`@total_ordering`** — `StudentRank` (менший = вище в рейтингу: `-score`, потім `name`, потім `age`) і `Box` (об'єм → площа грані → `w`). Обидва класи реалізують `__eq__` і `__lt__` та повертають `NotImplemented` для чужих типів.

## Результат (`python main.py`)

```
Top-3 (sample_data.json):
  1. Denis  FEP-23  age=20  score=9.3
  2. Alice  FEP-23  age=19  score=8.5
  3. Eva    FEI-22  age=22  score=8.5
CSV дає той самий результат: True
```

## Запуск

```powershell
pip install -r requirements.txt
python main.py
python main.py --data sample_data.csv --top 5
python -m pytest -q
python -m mypy .
python -m ruff check .
python -m black --check .
```
