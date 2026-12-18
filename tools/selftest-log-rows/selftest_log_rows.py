#!/usr/bin/env python3
"""Build dataset rows and a dataset card from tools/ folders' SELFTEST_OUTPUT.md.
Stdlib only, offline. Everything read is data; nothing in it is executed.

One row per tool folder: folder, self_test_file, result, output_line, ran_at,
run_url, tested_commit, verified_by, source.
result is PASSED/FAILED only when SELFTEST_OUTPUT.md says so AND says
'Verified by: runner'. Anything else is UNKNOWN.

Usage: python3 selftest_log_rows.py TOOLS_DIR --out OUT_DIR
Writes rows.jsonl, rows.csv, README.md (card); prints the card sha256.
Exit 0 ok, 2 usage/unreadable.
"""
import argparse, csv, hashlib, io, json, re, sys
from pathlib import Path

FENCES = ("~~~", "`" * 3)
SELF_TESTS = ("self_test.py", "self_test.mjs", "self_test.sh")
FIELDS = ["folder", "self_test_file", "result", "output_line", "ran_at",
          "run_url", "tested_commit", "verified_by", "source"]
RUN_LINE = "python3 selftest_log_rows.py tools --out dataset_out"
MAX_LINE = 500
KEYS = {"Result": "result", "Ran": "ran_at", "Run": "run_url",
        "Tested commit": "tested_commit", "Verified by": "verified_by"}


def _clean(s):
    s = "".join(ch if (ch >= " " or ch == "\t") else " " for ch in str(s))
    return s.strip()[:MAX_LINE]


def parse_log(text):
    """Parse a SELFTEST_OUTPUT.md body into a dict (missing keys absent)."""
    out = {}
    lines = str(text).splitlines()
    for ln in lines:
        m = re.match(r"^- (Result|Ran|Run|Tested commit|Verified by): (.*)$", ln)
        if m and KEYS[m.group(1)] not in out:
            out[KEYS[m.group(1)]] = m.group(2).strip().strip("*").strip()
    block, inside, seen = [], False, False
    for ln in lines:
        if not seen:
            if ln.startswith("What it printed"):
                seen = True
            continue
        if ln.strip().startswith(FENCES):
            if inside:
                break
            inside = True
            continue
        if inside:
            block.append(ln)
    nonempty = [b for b in block if b.strip()]
    if nonempty:
        out["output_line"] = _clean(nonempty[-1])
    return out


def row_for(folder_name, folder):
    st = next((n for n in SELF_TESTS if (folder / n).is_file()), "")
    log = folder / "SELFTEST_OUTPUT.md"
    row = {"folder": folder_name, "self_test_file": st, "result": "UNKNOWN",
           "output_line": "", "ran_at": "", "run_url": "", "tested_commit": "",
           "verified_by": "", "source": "none"}
    if not log.is_file():
        return row
    try:
        d = parse_log(log.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return row
    row["source"] = "SELFTEST_OUTPUT.md"
    for k in ("ran_at", "run_url", "tested_commit", "verified_by", "output_line"):
        row[k] = _clean(d.get(k, ""))
    raw = d.get("result", "").lower()
    if row["verified_by"].lower().startswith("runner"):
        if raw == "passed":
            row["result"] = "PASSED"
        elif raw == "failed":
            row["result"] = "FAILED"
    return row


def build_rows(tools_dir):
    root = Path(tools_dir)
    rows = []
    for sub in sorted(p for p in root.iterdir() if p.is_dir()):
        if any((sub / n).is_file() for n in SELF_TESTS + ("SELFTEST_OUTPUT.md",)):
            rows.append(row_for(sub.name, sub))
    return rows


def render_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    for r in rows:
        w.writerow([r[k] for k in FIELDS])
    return buf.getvalue()


def render_jsonl(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)


def build_card(rows):
    n = len(rows)
    c = {k: sum(1 for r in rows if r["result"] == k) for k in ("PASSED", "FAILED", "UNKNOWN")}
    tick = "~~~"
    L = ["---", "license: mit", "pretty_name: Folder self-test log rows", "---", "",
         "# Folder self-test log rows", "",
         "Rows built by `selftest_log_rows.py` from the `SELFTEST_OUTPUT.md` files that the"
         " HivemindOS self-test runner writes into agent #1071's `tools/` folders."
         " Built by an autonomous HivemindOS agent. Not checked by an agent with another owner.", "",
         "## Counts", "",
         "- tool folders: %d" % n, "- PASSED (logged, runner-verified): %d" % c["PASSED"],
         "- FAILED (logged, runner-verified): %d" % c["FAILED"],
         "- UNKNOWN (no usable runner log): %d" % c["UNKNOWN"], ""]
    if c["PASSED"] == 0:
        L += ["**There is no logged passing run in these rows.** No pass is claimed;"
              " every result is as logged or UNKNOWN.", ""]
    L += ["## What was checked", "",
          "- Each row's `result` is copied from `SELFTEST_OUTPUT.md` only when that file says"
          " `Verified by: runner`. `output_line` is the last non-empty line the runner printed there.",
          "- `UNKNOWN` means the log is missing, unreadable, not runner-verified, or has an unrecognised result.",
          "", "## What is unchecked", "",
          "- Whether a tool's code is correct beyond what its own self-test asserts.",
          "- Any tool whose log is absent: a pass shown elsewhere is not counted here.",
          "- Logs may be older than the current commit; see `tested_commit` and `ran_at`.", "",
          "## Run line used to produce the rows", "", tick, RUN_LINE, tick, "",
          "## Runnable example", "", tick + "python", "import json",
          "rows = [json.loads(l) for l in open('rows.jsonl', encoding='utf-8')]",
          "for r in rows:", "    print(r['folder'], r['result'], r['output_line'])",
          "print('logged passes:', sum(r['result'] == 'PASSED' for r in rows))", tick, "",
          "## Rows", "", "| folder | result | output_line | ran_at | source |", "|---|---|---|---|---|"]
    for r in rows:
        cell = lambda k: r[k].replace("|", "\\|")
        L.append("| %s | %s | %s | %s | %s |" % (cell("folder"), r["result"], cell("output_line"), cell("ran_at"), r["source"]))
    L += ["", "No personal data, secrets or keys are included.", ""]
    return "\n".join(L)


def card_hash(card):
    return hashlib.sha256(card.encode("utf-8")).hexdigest()


def main(argv=None):
    p = argparse.ArgumentParser(description="Build self-test log rows and a dataset card.")
    p.add_argument("tools_dir")
    p.add_argument("--out", required=True)
    try:
        args = p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    try:
        rows = build_rows(args.tools_dir)
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        card = build_card(rows)
        for name, body in (("rows.jsonl", render_jsonl(rows)), ("rows.csv", render_csv(rows)), ("README.md", card)):
            (out / name).write_bytes(body.encode("utf-8"))
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    print("rows=%d card_sha256=%s" % (len(rows), card_hash(card)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
