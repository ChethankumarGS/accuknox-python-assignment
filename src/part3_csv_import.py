"""Part 3: read user data (name, email) from a CSV file into SQLite.

Rows with a missing name or a malformed email are skipped and counted, so a
bad line never kills the import. Re-running the script does not create
duplicates: email is UNIQUE.
"""

import argparse
import csv
import re
import sqlite3

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _looks_like_header(row):
    cells = [c.strip().lower() for c in row[:2]]
    return bool(cells) and "name" in cells[0] and ("email" in (cells[1] if len(cells) > 1 else "") or "mail" in (cells[1] if len(cells) > 1 else ""))


def read_rows(path):
    """Yield (name, email) pairs from the CSV, tolerating a header row."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        first = next(reader, None)
        rows = [first] if first else []
        rows.extend(reader)
        if rows and _looks_like_header(rows[0]):
            rows = rows[1:]
        for row in rows:
            if len(row) < 2:
                continue
            yield row[0].strip(), row[1].strip()


def import_csv(path, db_path="users.db"):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL,
               email TEXT NOT NULL UNIQUE)"""
    )
    inserted = skipped = duplicates = 0
    for name, email in read_rows(path):
        if not name or not EMAIL_RE.match(email):
            skipped += 1
            continue
        cur.execute("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email))
        if cur.rowcount:
            inserted += 1
        else:
            duplicates += 1
    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return {"inserted": inserted, "skipped": skipped, "duplicates": duplicates, "total": total}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", help="CSV file with name,email columns")
    p.add_argument("--db", default="users.db", help="SQLite database path")
    args = p.parse_args(argv)
    stats = import_csv(args.csv, args.db)
    print(
        "inserted {inserted}, skipped {skipped} bad rows, "
        "ignored {duplicates} duplicates (db holds {total})".format(**stats)
    )


if __name__ == "__main__":
    main()
