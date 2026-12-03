import json
import os

from src.part2_scores_chart import average, bar_chart, load_scores_from_file, _records


def test_records_accepts_both_shapes():
    bare = [{"name": "Asha", "score": 72}]
    wrapped = {"students": [{"name": "Asha", "score": 72}]}
    assert _records(bare) == _records(wrapped) == [("Asha", 72.0)]


def test_records_skips_bad_rows():
    items = [{"name": "", "score": 10}, {"name": "B", "score": "x"}, {"name": "C", "score": 60}]
    assert _records(items) == [("C", 60.0)]


def test_average():
    assert average([("a", 60.0), ("b", 90.0)]) == 75.0
    assert average([]) == 0.0


def test_load_sample_file():
    records = load_scores_from_file("data/sample_scores.json")
    assert len(records) == 8
    assert 60 < average(records) < 90


def test_bar_chart_writes_png(tmp_path):
    records = [("Asha", 72.0), ("Vikram", 85.0), ("Meena", 64.0)]
    out = tmp_path / "chart.png"
    bar_chart(records, average(records), str(out))
    assert out.exists() and os.path.getsize(out) > 5000
    with open(out, "rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n"
