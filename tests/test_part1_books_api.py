import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from src.part1_books_api import (display, fetch_books, load_books_from_file,
                                 normalize, store)

DOCS = [
    {"title": "Fluent Python", "author_name": ["Luciano Ramalho"], "first_publish_year": 2015},
    {"title": "Think Python", "author_name": ["Allen B. Downey"], "first_publish_year": 2012},
    {"title": "", "author_name": ["Ghost"], "first_publish_year": 2020},  # dropped
]


def test_normalize_drops_empty_titles():
    rows = normalize(DOCS)
    assert len(rows) == 2
    assert rows[0] == ("Fluent Python", "Luciano Ramalho", 2015)


def test_normalize_handles_missing_author_and_year():
    rows = normalize([{"title": "Solo Book"}])
    assert rows == [("Solo Book", "Unknown", None)]


def test_store_is_idempotent(tmp_path):
    db = tmp_path / "b.db"
    rows = normalize(DOCS)
    inserted1, total1 = store(rows, str(db))
    inserted2, total2 = store(rows, str(db))
    assert (inserted1, total1) == (2, 2)
    assert (inserted2, total2) == (0, 2)


def test_display_prints_all_rows(tmp_path, capsys):
    db = tmp_path / "b.db"
    store(normalize(DOCS), str(db))
    n = display(str(db))
    out = capsys.readouterr().out
    assert n == 2
    assert "Fluent Python" in out and "Think Python" in out


def test_load_books_from_file(tmp_path):
    p = tmp_path / "books.json"
    p.write_text(json.dumps({"docs": DOCS}))
    assert len(load_books_from_file(str(p))) == 3


def test_fetch_books_over_http():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps({"docs": DOCS}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        docs = fetch_books(f"http://127.0.0.1:{server.server_port}/books")
        assert len(docs) == 3
    finally:
        server.shutdown()
