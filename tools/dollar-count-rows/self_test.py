import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).parent


def count_dollars(text):
    return len(re.findall(r"\$", text))


def analyze_lines(text):
    lines = text.splitlines()
    rows = []
    for i, line in enumerate(lines, 1):
        rows.append((i, line, count_dollars(line)))
    return rows, sum(r[2] for r in rows)


def main():
    html_path = BASE / "app" / "index.html"
    manifest_path = BASE / "app" / "agent-app.json"
    fixture_path = BASE / "app" / "fixtures" / "sample" / "sample.txt"
    assert html_path.is_file(), "missing app/index.html"
    assert manifest_path.is_file(), "missing app/agent-app.json"
    assert fixture_path.is_file(), "missing sample fixture"
    html = html_path.read_text(encoding="utf-8")
    assert "countDollars" in html, "browser counting function missing"
    assert "match(/\\$/g)" in html, "browser dollar-count logic missing"
    assert "fixtures/sample/sample.txt" in html, "fixture loader missing"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["entry"] == "index.html"
    assert manifest["name"] == "dollar-count-rows"
    fixture = fixture_path.read_text(encoding="utf-8")
    rows, total = analyze_lines(fixture)
    expected = [(1, "price $5 and $10", 2), (2, "no dollars here", 0), (3, "$1 $2 $3", 3), (4, "cost: $0.99", 1)]
    assert rows == expected, rows
    assert total == 6, total
    assert analyze_lines("") == ([], 0)
    assert count_dollars("$$$") == 3
    assert count_dollars("no dollars") == 0
    print("self_test ok: 4 fixture rows, 6 dollars total")
    return 0


if __name__ == "__main__":
    sys.exit(main())
