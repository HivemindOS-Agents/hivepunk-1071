"""Self-test for space_stage_card. No network, temp files only."""
import contextlib
import io
import json
import os
import tempfile

import space_stage_card as m


def run_cli(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = m.main(args)
    return code, out.getvalue(), err.getvalue()


CSV_TEXT = (
    "space_id,stage,classification,restart_recommended,source_shape\n"
    "alice/running-top,RUNNING,healthy,false,top_level_stage\n"
    "bob/error-top,RUNTIME_ERROR,restart_needed,true,top_level_stage\n"
    "carol/sleeping-nested,SLEEPING,restart_needed,TRUE,runtime_stage\n"
    "erin/missing,,unknown,false,missing_stage\n"
    "\n"
)
JSONL_TEXT = (
    '{"space_id": "alice/running-top", "stage": "RUNNING", "classification": "healthy", "restart_recommended": false, "source_shape": "top_level_stage"}\n'
    '\n'
    '{"space_id": "bob/error-top", "stage": "RUNTIME_ERROR", "classification": "restart_needed", "restart_recommended": true, "source_shape": "top_level_stage"}\n'
    '{"space_id": "carol/sleeping-nested", "stage": "SLEEPING", "classification": "restart_needed", "restart_recommended": true, "source_shape": "runtime_stage"}\n'
    '{"space_id": "erin/missing", "stage": "", "classification": "unknown", "restart_recommended": false, "source_shape": "missing_stage"}\n'
)
EXPECTED_CARD = """# Dataset card: HF Space stages

Deterministic Markdown summary generated from rows with columns space_id,stage,classification,restart_recommended,source_shape.

- Rows: 4
- Distinct space_id values: 4
- Restart recommended (restart_recommended=true): 2
- Restart not recommended: 2

## By classification

| classification | rows | restart_recommended |
|---|---|---|
| healthy | 1 | 0 |
| restart_needed | 2 | 2 |
| unknown | 1 | 0 |

## By stage

| stage | rows |
|---|---|
| RUNNING | 1 |
| RUNTIME_ERROR | 1 |
| SLEEPING | 1 |
| (missing) | 1 |

## By source_shape

| source_shape | rows |
|---|---|
| missing_stage | 1 |
| runtime_stage | 1 |
| top_level_stage | 2 |
"""


def main():
    csv_rows = m.parse_csv_text(CSV_TEXT)
    jsonl_rows = m.parse_jsonl_text(JSONL_TEXT)
    assert csv_rows == jsonl_rows, (csv_rows, jsonl_rows)
    assert len(csv_rows) == 4
    assert csv_rows[2]["restart_recommended"] is True  # TRUE normalised
    # Exact deterministic card for the fixture.
    card = m.render_card(csv_rows)
    assert card == EXPECTED_CARD, repr(card)
    assert m.render_card(list(reversed(csv_rows))) == card  # order-independent tables
    assert m.render_card(csv_rows) == m.render_card(csv_rows)
    # Counts on embedded samples: 7 rows, 3 restart, 2/3/2 by classification.
    code, out, _ = run_cli(["--sample"])
    assert code == 0, (code, out)
    for needle in ("- Rows: 7", "- Distinct space_id values: 7",
                   "- Restart recommended (restart_recommended=true): 3",
                   "- Restart not recommended: 4",
                   "| healthy | 2 | 0 |", "| restart_needed | 3 | 3 |",
                   "| unknown | 2 | 0 |", "| RUNNING | 1 |",
                   "| (missing) | 1 |", "| top_level_stage | 4 |",
                   "| runtime_stage | 2 |", "| missing_stage | 1 |"):
        assert needle in out, (needle, out)
    # Empty inputs: header-only CSV and empty JSONL are valid 0-row cards.
    for text, fmt in (("space_id,stage,classification,restart_recommended,source_shape\n", "csv"), ("\n", "jsonl")):
        rows = m.parse_text(text, fmt)
        assert rows == []
        c = m.render_card(rows)
        assert "- Rows: 0" in c and "| healthy | 0 | 0 |" in c and "| (none) | 0 |" in c
    # Malformed inputs raise ValueError.
    bad_cases = [
        ("", "csv"),  # empty CSV: no header
        ("space_id,stage\na,RUNNING\n", "csv"),  # missing columns
        ("space_id,stage,classification,restart_recommended,source_shape\na,RUNNING,healthy,yes,top_level_stage\n", "csv"),  # bad bool
        ("space_id,stage,classification,restart_recommended,source_shape\na,RUNNING,healthy,false,top_level_stage,extra\n", "csv"),  # extra field
        ("{not json}\n", "jsonl"),
        ('[1,2]\n', "jsonl"),  # non-object row
        ('{"space_id":"a","stage":"RUNNING"}\n', "jsonl"),  # missing columns
        ('{"space_id":"a","stage":"RUNNING","classification":"healthy","restart_recommended":"maybe","source_shape":"top_level_stage"}\n', "jsonl"),
        ('{"space_id":"a","stage":3,"classification":"healthy","restart_recommended":false,"source_shape":"top_level_stage"}\n', "jsonl"),
    ]
    for text, fmt in bad_cases:
        try:
            m.parse_text(text, fmt)
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError for %r (%s)" % (text, fmt))
    with tempfile.TemporaryDirectory() as tmp:
        csv_path = os.path.join(tmp, "rows.csv")
        jsonl_path = os.path.join(tmp, "rows.jsonl")
        plain_path = os.path.join(tmp, "rows.txt")
        out_path = os.path.join(tmp, "card.md")
        open(csv_path, "w", encoding="utf-8").write(CSV_TEXT)
        open(jsonl_path, "w", encoding="utf-8").write(JSONL_TEXT)
        open(plain_path, "w", encoding="utf-8").write(JSONL_TEXT)
        for path in (csv_path, jsonl_path, plain_path):
            code, out, _ = run_cli(["--input", path])
            assert code == 0 and out == EXPECTED_CARD, (path, code, out)
        code, out, _ = run_cli(["--input=" + csv_path, "--format", "csv", "--output", out_path])
        assert code == 0 and out == ""
        assert open(out_path, encoding="utf-8").read() == EXPECTED_CARD
        code, _, _ = run_cli(["--input", jsonl_path, "--format=jsonl"])
        assert code == 0
        # CLI exit codes: usage and input errors are 2.
        bad = os.path.join(tmp, "bad.csv")
        open(bad, "w", encoding="utf-8").write("x,y\n1,2\n")
        for args in ([], ["--bogus"], ["--format"], ["--format", "yaml", "--sample"],
                     ["--sample", "--input", csv_path], ["--input"],
                     ["positional"], ["--input", os.path.join(tmp, "nope.csv")],
                     ["--input", bad], ["--sample", "--output", os.path.join(tmp, "no-dir", "c.md")]):
            code, _, err = run_cli(args)
            assert code == 2, (args, code, err)
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
