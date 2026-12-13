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


def cli(*args):
    return subprocess.run([sys.executable, os.path.join(HERE, "http_status_rows.py")] + list(args), capture_output=True, text=True, timeout=30)


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def tampered(rows, code, **changes):
    out = []
    for r in rows:
        r = dict(r)
        if r["code"] == code:
            r.update(changes)
        out.append(r)
    return out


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
        proc = cli("--out-dir", tmp)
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
        proc2 = cli()
        check("cli stdout csv by default", proc2.returncode == 0 and proc2.stdout == csv_text, proc2.stderr[:200])
        proc3 = cli("--format", "jsonl")
        check("cli stdout jsonl with --format", proc3.returncode == 0 and proc3.stdout == jsonl_text, proc3.stderr[:200])

        # --- validate: unit level ---------------------------------------
        rep_ok = m.validate_rows(rows)
        check("validate_rows(live rows) ok", rep_ok["ok"] and not rep_ok["missing"] and not rep_ok["extra"] and not rep_ok["mismatched"], rep_ok)
        rep_t = m.validate_rows(tampered(rows, 404, phrase="Definitely Not Found-ish"))
        check("validate_rows tampered phrase not ok", not rep_t["ok"])
        check("validate_rows tampered phrase names code/field", any(x["code"] == 404 and x["field"] == "phrase" for x in rep_t["mismatched"]), rep_t["mismatched"])
        rep_k = m.validate_rows(tampered(rows, 200, klass="9xx"))
        check("validate_rows tampered klass not ok", not rep_k["ok"] and any(x["code"] == 200 and x["field"] == "klass" and x["expected"] == "2xx" and x["got"] == "9xx" for x in rep_k["mismatched"]), rep_k["mismatched"])
        dropped = [r for r in rows if r["code"] != 418] or rows[1:]  # 418 may not exist everywhere
        dropped_code = dropped[0]["code"] if len(dropped) == len(rows) - 1 else None
        # Prefer a guaranteed-present code for the missing fixture.
        target_missing = 404 if 404 in by_code else rows[0]["code"]
        rep_m = m.validate_rows([r for r in rows if r["code"] != target_missing])
        check("validate_rows missing row not ok", not rep_m["ok"] and rep_m["missing"] == [target_missing], rep_m)
        rep_x = m.validate_rows(rows + [{"code": 999, "name": "BOGUS", "phrase": "Bogus", "klass": "9xx"}])
        check("validate_rows extra row not ok", not rep_x["ok"] and rep_x["extra"] == [999], rep_x)
        rep_d = m.validate_rows(rows + [dict(by_code[200])])
        check("validate_rows duplicate code not ok", not rep_d["ok"] and rep_d["duplicates"] == [200], rep_d)
        check("format_report ok line", "OK" in m.format_report(rep_ok))
        check("format_report missing line", ("missing: code %d" % target_missing) in m.format_report(rep_m), m.format_report(rep_m))
        check("format_report extra line", "extra: code 999" in m.format_report(rep_x))
        check("format_report mismatched line", "mismatched: code 404 field phrase" in m.format_report(rep_t), m.format_report(rep_t))

        # --- validate: fixture files through the CLI --------------------
        ok_csv = os.path.join(tmp, "ok.csv")
        ok_jsonl = os.path.join(tmp, "ok.jsonl")
        write(ok_csv, csv_text)
        write(ok_jsonl, jsonl_text)
        p = cli("validate", ok_csv)
        check("cli validate ok csv exit 0", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout[:200], p.stderr[:200]))
        p = cli("validate", ok_jsonl)
        check("cli validate ok jsonl exit 0", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout[:200], p.stderr[:200]))
        p = cli("--validate", ok_csv)
        check("cli --validate ok csv exit 0", p.returncode == 0, (p.returncode, p.stderr[:200]))
        # Format sniffing/override: jsonl content in a .txt file.
        txt_path = os.path.join(tmp, "rows.txt")
        write(txt_path, jsonl_text)
        p = cli("validate", txt_path)
        check("cli validate sniffs jsonl content", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout[:120], p.stderr[:200]))

        # Tampered fixture: change 404's phrase in both formats.
        bad_csv = os.path.join(tmp, "tampered.csv")
        write(bad_csv, m.rows_to_csv(tampered(rows, 404, phrase="Totally Wrong")))
        p = cli("validate", bad_csv)
        check("cli validate tampered csv exit 1", p.returncode == 1, (p.returncode, p.stdout[:200]))
        check("cli validate tampered csv reports field", "mismatched: code 404 field phrase" in p.stdout and "Totally Wrong" in p.stdout, p.stdout[:300])
        bad_jsonl = os.path.join(tmp, "tampered.jsonl")
        write(bad_jsonl, m.rows_to_jsonl(tampered(rows, 200, name="OKAY")))
        p = cli("validate", bad_jsonl)
        check("cli validate tampered jsonl exit 1", p.returncode == 1 and "mismatched: code 200 field name" in p.stdout, (p.returncode, p.stdout[:300]))

        # Missing-row fixture.
        miss_path = os.path.join(tmp, "missing.csv")
        write(miss_path, m.rows_to_csv([r for r in rows if r["code"] != target_missing]))
        p = cli("validate", miss_path)
        check("cli validate missing exit 1", p.returncode == 1 and ("missing: code %d" % target_missing) in p.stdout, (p.returncode, p.stdout[:300]))

        # Extra-row fixture.
        extra_path = os.path.join(tmp, "extra.jsonl")
        write(extra_path, m.rows_to_jsonl(rows + [{"code": 999, "name": "BOGUS", "phrase": "Bogus", "klass": "9xx"}]))
        p = cli("validate", extra_path)
        check("cli validate extra exit 1", p.returncode == 1 and "extra: code 999" in p.stdout, (p.returncode, p.stdout[:300]))

        # Unreadable / malformed inputs are non-zero but distinct from mismatch.
        p = cli("validate", os.path.join(tmp, "no-such-file.csv"))
        check("cli validate missing file exit 2", p.returncode == 2, (p.returncode, p.stdout[:120], p.stderr[:200]))
        junk = os.path.join(tmp, "junk.jsonl")
        write(junk, jsonl_text.splitlines()[0] + "\n{not json\n")
        p = cli("validate", junk)
        check("cli validate junk jsonl non-zero", p.returncode == 1 and "invalid JSON" in p.stdout, (p.returncode, p.stdout[:300]))

    failed = [n for n, ok in CHECKS if not ok]
    if failed:
        print("self-test: %d of %d checks failed: %s" % (len(failed), len(CHECKS), ", ".join(failed)))
        return 1
    print("self-test: all checks passed (%d checks)" % len(CHECKS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
