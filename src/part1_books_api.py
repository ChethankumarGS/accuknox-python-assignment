"""Part 1: fetch books from a REST API, store them in SQLite, display them.

Default source is the Open Library search API (no key needed). Any other URL
that returns the same JSON shape works via --url, and --file reads a saved
response instead (used for tests and offline runs).
"""

import argparse
import json
import sqlite3
import sys
import urllib.request

DEFAULT_URL = "https://openlibrary.org/search.json?q=python+programming&limit=15"
FIELDS = "title,author_name,first_publish_year"


def fetch_books(url=DEFAULT_URL, timeout=20):
    """Fetch the raw book docs from the API and return them as a list of dicts."""
    sep = "&" if "?" in url else "?"
    full_url = url + sep + "fields=" + FIELDS
    req = urllib.request.Request(full_url, headers={"User-Agent": "books-fetcher/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("docs", [])


def load_books_from_file(path):
    """Read a saved API response from disk (same shape as the live API)."""
    with open(path, encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("docs", payload if isinstance(payload, list) else [])


def normalize(docs):
    """Turn raw API docs into (title, author, year) rows, skipping junk."""
    rows = []
    for d in docs:
        title = (d.get("title") or "").strip()
        authors = d.get("author_name") or []
        author = ", ".join(authors[:2]).strip() or "Unknown"
        year = d.get("first_publish_year")
        if not title:
            continue
        rows.append((title, author, year))
    return rows


def store(rows, db_path="books.db"):
    """Insert rows into SQLite. Re-runs do not duplicate books."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS books (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               title TEXT NOT NULL,
               author TEXT NOT NULL,
               year INTEGER,
               UNIQUE(title, author))"""
    )
    inserted = 0
    for title, author, year in rows:
        cur.execute(
            "INSERT OR IGNORE INTO books (title, author, year) VALUES (?, ?, ?)",
            (title, author, year),
        )
        inserted += cur.rowcount
    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    conn.close()
    return inserted, total


def display(db_path="books.db"):
    """Print the stored books as a simple table."""
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        "SELECT title, author, year FROM books ORDER BY year IS NULL, year, title"
    ).fetchall()
    conn.close()
    print(f"{'TITLE':<55} {'AUTHOR':<30} YEAR")
    print("-" * 95)
    for title, author, year in rows:
        t = title if len(title) <= 52 else title[:49] + "..."
        a = author if len(author) <= 28 else author[:25] + "..."
        print(f"{t:<55} {a:<30} {year if year else '-'}")
    return len(rows)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", default=DEFAULT_URL, help="books API URL")
    p.add_argument("--file", help="read a saved API response instead of the network")
    p.add_argument("--db", default="books.db", help="SQLite database path")
    args = p.parse_args(argv)

    docs = load_books_from_file(args.file) if args.file else fetch_books(args.url)
    rows = normalize(docs)
    inserted, total = store(rows, args.db)
    print(f"Fetched {len(docs)} docs, kept {len(rows)}, inserted {inserted} new (db holds {total}).")
    display(args.db)


if __name__ == "__main__":
    main()
