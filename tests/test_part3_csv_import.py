import sqlite3

from src.part3_csv_import import import_csv, read_rows


def test_read_rows_skips_header(tmp_path):
    p = tmp_path / "u.csv"
    p.write_text("name,email\nAsha,a@example.com\n")
    assert list(read_rows(str(p))) == [("Asha", "a@example.com")]


def test_import_counts_inserts_skips_and_duplicates(tmp_path):
    db = tmp_path / "u.db"
    stats1 = import_csv("data/users.csv", str(db))
    assert stats1["inserted"] == 3   # 3 valid, unique users in the sample CSV
    assert stats1["skipped"] == 2    # empty name + malformed email
    assert stats1["duplicates"] == 1
    assert stats1["total"] == 3
    stats2 = import_csv("data/users.csv", str(db))
    assert stats2["inserted"] == 0 and stats2["total"] == 3


def test_imported_rows_are_queryable(tmp_path):
    db = tmp_path / "u.db"
    import_csv("data/users.csv", str(db))
    conn = sqlite3.connect(str(db))
    rows = conn.execute("SELECT name, email FROM users ORDER BY name").fetchall()
    conn.close()
    assert ("Asha Rao", "asha.rao@example.com") in rows
