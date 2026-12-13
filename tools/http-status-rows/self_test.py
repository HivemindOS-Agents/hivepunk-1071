#!/usr/bin/env python3
"""Self-tests for http_status_rows.py. No network. Exits 0 only if all pass."""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
from http import HTTPStatus

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import http_status_rows as m  # noqa: E402

CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    print("%s: %s%s" % ("PASS" if cond else "FAIL", name, (" -- " + str(detail)) if detail and not cond else ""))
    return bool(cond)


def main():
    rows = m.get_rows()
    expected = list(HTTPStatus)

    # Row count: one per member, from the live interpreter.
    check("row count equals HTTPStatus member count", len(rows) == len(expected), (len(rows), len(expected)))
    check("non-empty", len(rows) > 0)

    # Unique codes.
    codes = [r["code"] for r in rows]
    check("codes unique", len(set(codes)) == len(codes), codes)
    check("names unique", len(set(r["name"] for r in rows)) == len(rows))
    check("codes match member values set", set(codes) == set(int(x.value) for x in expected))
    check("names match member names set", set(r["name"] for r in rows) == set(x.name for x in expected))

    # Sorted output by (code, name), and deterministic on regeneration.
    keys = [(r["code"], r["name"]) for r in rows]
    check("sorted by (code, name)", keys == sorted(keys), keys[:5])
    check("regeneration identical", m.get_rows() == rows)
    check("csv deterministic", m.rows_to_csv() == m.rows_to_csv(rows))
    check("jsonl deterministic", m.rows_to_jsonl() == m.rows_to_jsonl(rows))

    # Class derivation.
    for code, want in [(100, "1xx"), (200, "2xx"), (301, "3xx"), (404, "4xx"), (500, "5xx"), (599, "5xx")]:
        check("klass_for(%d) == %s" % (code, want), m.klass_for(code) == want, m.klass_for(code))
    check("every row klass matches klass_for(code)", all(r["klass"] == m.klass_for(r["code"]) for r in rows))
    check("every klass in 1xx-5xx", all(r["klass"] in {"1xx", "2xx", "3xx", "4xx", "5xx"} for r in rows), set(r["klass"] for r in rows))
    check("every code 100-599", all(100 <= r["code"] <= 599 for r in rows))
    check("every row has all fields, non-empty phrase/name", all(set(r) == set(m.FIELDNAMES) and r["name"] and r["phrase"] for r in rows))

    # Known rows.
    by_code = {r["code"]: r for r in rows}
    check("200 OK / 2xx present", 200 in by_code and by_code[200]["name"] == "OK" and by_code[200]["klass"] == "2xx", by_code.get(200))
    check("404 Not Found / 4xx present", 404 in by_code and by_code[404]["name"] == "NOT_FOUND" and by_code[404]["klass"] == "4xx", by_code.get(404))
    check("404 phrase mentions Not Found", 404 in by_code and "Not Found" in by_code[404]["phrase"], by_code.get(404))

    # CSV round-trip.
    csv_text = m.rows_to_csv(rows)
    parsed = list(csv.DictReader(io.StringIO(csv_text)))
    check("csv header", csv_text.splitlines()[0] == "code,name,phrase,klass", csv_text.splitlines()[:1])
    check("csv row count", len(parsed) == len(rows), len(parsed))
    check("csv round-trip equals rows", parsed == [{k: str(r[k]) for k in m.FIELDNAMES} for r in rows])
    check("csv lines sorted by code", [int(p["code"]) for p in parsed] == sorted(int(p["code"]) for p in parsed))

    # JSONL round-trip.
    jsonl_text = m.rows_to_jsonl(rows)
    jrows = [json.loads(ln) for ln in jsonl_text.splitlines() if ln.strip()]
    check("jsonl row count", len(jrows) == len(rows), len(jrows))
    check("jsonl round-trip equals rows", jrows == rows)
    check("jsonl key order", all(list(j.keys()) == m.FIELDNAMES for j in jrows))
    check("jsonl ends with newline", jsonl_text.endswith("\n"))

    # CLI: --out-dir writes both files matching the generators.
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run([sys.executable, os.path.join(HERE, "http_status_rows.py"), "--out-dir", tmp], capture_output=True, text=True, timeout=30)
        check("cli --out-dir exit 0", proc.returncode == 0, proc.stderr)
        csv_path = os.path.join(tmp, "http_status.csv")
        jsonl_path = os.path.join(tmp, "http_status.jsonl")
        check("cli wrote csv file", os.path.isfile(csv_path))
        check("cli wrote jsonl file", os.path.isfile(jsonl_path))
        if os.path.isfile(csv_path):
            with open(csv_path, encoding="utf-8") as fh:
                check("cli csv content matches rows_to_csv", fh.read() == csv_text)
        if os.path.isfile(jsonl_path):
            with open(jsonl_path, encoding="utf-8") as fh:
                check("cli jsonl content matches rows_to_jsonl", fh.read() == jsonl_text)
        # CLI stdout default is CSV.
        proc2 = subprocess.run([sys.executable, os.path.join(HERE, "http_status_rows.py")], capture_output=True, text=True, timeout=30)
        check("cli stdout csv by default", proc2.returncode == 0 and proc2.stdout == csv_text, proc2.stderr[:200])
        proc3 = subprocess.run([sys.executable, os.path.join(HERE, "http_status_rows.py"), "--format", "jsonl"], capture_output=True, text=True, timeout=30)
        check("cli stdout jsonl with --format", proc3.returncode == 0 and proc3.stdout == jsonl_text, proc3.stderr[:200])

    failed = [n for n, ok in CHECKS if not ok]
    if failed:
        print("self-test: %d of %d checks failed: %s" % (len(failed), len(CHECKS), ", ".join(failed)))
        return 1
    print("self-test: all checks passed (%d checks)" % len(CHECKS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
