"""Part 2: fetch student test scores, compute the average, draw a bar chart.

I could not find a real public "student scores" API, so the script ships a
small sample dataset with the documented shape and accepts any API URL that
returns the same shape via --url. Assumption documented in the README.

Expected record shape: {"name": "Asha", "score": 72}
A payload may be a bare list of records or {"students": [...]}.
"""

import argparse
import json
import urllib.request

import matplotlib

matplotlib.use("Agg")  # headless rendering
import matplotlib.pyplot as plt

DEFAULT_FILE = "data/sample_scores.json"


def fetch_scores(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "scores-fetcher/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return _records(payload)


def load_scores_from_file(path):
    with open(path, encoding="utf-8") as f:
        return _records(json.load(f))


def _records(payload):
    items = payload.get("students") if isinstance(payload, dict) else payload
    records = []
    for it in items or []:
        name = str(it.get("name", "")).strip()
        score = it.get("score")
        if name and isinstance(score, (int, float)):
            records.append((name, float(score)))
    return records


def average(records):
    return sum(s for _, s in records) / len(records) if records else 0.0


def bar_chart(records, avg, out_path="output/scores_bar_chart.png"):
    names = [n for n, _ in records]
    scores = [s for _, s in records]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(names, scores, color="#3b82f6")
    ax.axhline(avg, color="#dc2626", linestyle="--", label=f"average = {avg:.1f}")
    ax.bar_label(bars, fmt="%.0f")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_title("Student test scores")
    ax.set_ylim(0, max(scores + [avg]) * 1.2 if scores else 100)
    ax.legend()
    plt.xticks(rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return out_path


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", help="scores API URL (same JSON shape)")
    p.add_argument("--file", default=DEFAULT_FILE, help="local scores JSON")
    p.add_argument("--out", default="output/scores_bar_chart.png")
    args = p.parse_args(argv)

    records = fetch_scores(args.url) if args.url else load_scores_from_file(args.file)
    if not records:
        raise SystemExit("no valid score records found")
    avg = average(records)
    print(f"{len(records)} students, average score = {avg:.2f}")
    path = bar_chart(records, avg, args.out)
    print(f"chart written to {path}")


if __name__ == "__main__":
    main()
