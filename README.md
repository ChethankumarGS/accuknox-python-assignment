# AccuKnox Python Assignment

My solutions for the three Python problems in the AccuKnox AI Security Engineer assignment: fetching data from a REST API into SQLite, computing an average with a bar chart, and importing a CSV into a database.

## What each part does

**Part 1 - API to SQLite (`src/part1_books_api.py`)**
Fetches a list of books (title, author, publication year) from the Open Library search API, stores them in a SQLite table, and prints them as a table. Re-running it does not insert duplicates (`UNIQUE(title, author)` + `INSERT OR IGNORE`).

```
python3 src/part1_books_api.py                 # live API
python3 src/part1_books_api.py --file data/sample_books.json   # offline sample
```

**Part 2 - Scores average + bar chart (`src/part2_scores_chart.py`)**
Reads student test scores, computes the average, and saves a bar chart with the average marked as a dashed line (`output/scores_bar_chart.png`).

```
python3 src/part2_scores_chart.py              # bundled sample data
python3 src/part2_scores_chart.py --url <api-url>   # any API with the same JSON shape
```

**Part 3 - CSV import (`src/part3_csv_import.py`)**
Reads a CSV of `name,email` rows into a SQLite `users` table. Rows with a blank name or a malformed email are skipped and counted, and duplicate emails are ignored instead of failing.

```
python3 src/part3_csv_import.py data/users.csv
```

## Assumptions I made

- Part 1: the assignment says "the API provides a list of books", so I used the Open Library search API since it needs no key. `--url` takes any endpoint returning the same JSON shape, and `--file` reads a saved response for offline runs.
- Part 2: I could not find a real public student-scores API, so the script ships a sample dataset in the documented shape (`{"name": ..., "score": ...}`) and accepts a live API URL through `--url`.
- Scores are treated as numbers; non-numeric or incomplete records are skipped.

## Tests

14 pytest tests cover normalization, idempotent database writes, CSV validation, the chart output, and the HTTP fetch path against a local stub server (no network needed):

```
pip install -r requirements.txt
python3 -m pytest -q
```

## Layout

```
src/    the three scripts
tests/  pytest suite
data/   sample inputs (books JSON, scores JSON, users CSV)
output/ generated chart
```
