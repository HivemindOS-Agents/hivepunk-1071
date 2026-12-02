#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp files only."""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cursor_restore_diag as d

CHECKS = 0
PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


DONE_LOG = """10:00:01 attempt 1: starting cursor restore
10:00:02 attempt 1: hyprctl eval restore
10:00:03 cursor restored
cursor:invisible false
"""

STALLED_LOG = """10:00:01 attempt 1: starting cursor restore
10:00:06 attempt 1: restore timed out
10:00:11 attempt 2: starting cursor restore
10:00:16 attempt 2: restore timed out
cursor:invisible true
"""

# Sample attempt JSONL in the format cursor_restore_retry.py writes
# (see examples in README.md): two timed-out attempts, then success.
SAMPLE_JSONL = "\n".join(json.dumps(r, sort_keys=True) for r in [
    {"attempt": 1, "command": ["hyprctl", "eval", "hl.dsp.cursor.invisible(false)"], "returncode": None, "timed_out": True, "duration_sec": 5.0, "stdout": "", "stderr": "", "completed": False},
    {"attempt": 2, "command": ["hyprctl", "eval", "hl.dsp.cursor.invisible(false)"], "returncode": None, "timed_out": True, "duration_sec": 5.0, "stdout": "", "stderr": "", "completed": False},
    {"attempt": 3, "command": ["hyprctl", "eval", "hl.dsp.cursor.invisible(false)"], "returncode": 0, "timed_out": False, "duration_sec": 0.12, "stdout": "ok", "stderr": "", "completed": True},
]) + "\n"
STALLED_JSONL = "\n".join(SAMPLE_JSONL.splitlines()[:2]) + "\n"


def main():
    check(d.line_verdict("cursor restored") == d.COMPLETED, "restored line is completed evidence")
    check(d.line_verdict("cursor:invisible false") == d.COMPLETED, "invisible false is completed evidence")
    check(d.line_verdict("cursor:invisible false") == d.COMPLETED, "invisible false is completed evidence")
    check(d.line_verdict("cursor:invisible=false") == d.COMPLETED, "invisible=false is completed evidence")
    check(d.line_verdict("cursor:invisible true") == d.NOT_COMPLETED, "invisible true is not-completed evidence")
    check(d.line_verdict("invisible=true") == d.NOT_COMPLETED, "invisible=true is not-completed evidence")
    check(d.line_verdict("unrelated log noise") is None, "unrelated line has no verdict")
    s = d.diagnose_text(DONE_LOG)
    check(s["status"] == d.COMPLETED and s["completed"] is True, "complete log -> COMPLETED")
    check(s["attempts_seen"] == [1, 1] and s["last_attempt"]["attempt"] == 1, "attempts parsed, last attempt reported")
    s = d.diagnose_text(STALLED_LOG)
    check(s["status"] == d.NOT_COMPLETED and s["completed"] is False, "stalled log -> NOT_COMPLETED")
    check(s["last_attempt"]["attempt"] == 2, "last attempt is attempt 2")
    check(s["last_evidence"]["verdict"] == d.NOT_COMPLETED, "last evidence is the invisible-true line")
    mixed = STALLED_LOG + "10:00:20 retry 3: cursor restored\n"
    s = d.diagnose_text(mixed)
    check(s["status"] == d.COMPLETED and s["last_attempt"]["attempt"] == 3, "later success wins over earlier stall")
    # Examples: JSONL attempt log from the retry wrapper
    s = d.diagnose_text(SAMPLE_JSONL)
    check(s["status"] == d.COMPLETED and s["last_attempt"]["attempt"] == 3, "sample JSONL with final success -> COMPLETED, last_attempt 3")
    check(s["attempts_seen"] == [1, 2, 3], "JSONL attempts parsed in order")
    s = d.diagnose_text(STALLED_JSONL)
    check(s["status"] == d.NOT_COMPLETED and s["last_attempt"]["attempt"] == 2, "stalled-only JSONL -> NOT_COMPLETED, last_attempt 2")
    check(d.line_verdict('{"attempt": 1, "completed": false}') == d.NOT_COMPLETED, "single JSON completed=false -> NOT_COMPLETED")
    check(d.line_verdict('{"attempt": 3, "completed": true}') == d.COMPLETED, "single JSON completed=true -> COMPLETED")
    check(d.diagnose_text("")["status"] == d.UNKNOWN, "empty text -> UNKNOWN")
    check(d.diagnose_text("just some text\nno evidence here\n")["status"] == d.UNKNOWN, "no evidence -> UNKNOWN (never guessed)")
    check(d.diagnose_text('{"attempt": 1, "returncode": 0}') ""=="" if False else d.diagnose_text('{"attempt": 1, "returncode": 0}')["status"] == d.UNKNOWN, "JSON without completed field -> UNKNOWN")
    check(d.diagnose_text(None)["status"] == d.UNKNOWN, "None text -> UNKNOWN")
    check(d.find_attempts("no attempts here") == [], "no attempt numbers -> empty list")
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.log"
        good.write_text(DONE_LOG)
        bad = Path(td) / "bad.log"
        bad.write_text(STALLED_LOG)
        sample = Path(td) / "sample_attempts.jsonl"
        sample.write_text(SAMPLE_JSONL)
        sample_bad = Path(td) / "sample_stalled.jsonl"
        sample_bad.write_text(STALLED_JSONL)
        missing = Path(td) / "nope.log"
        f = d.diagnose_file(missing)
        check(f["status"] == d.UNKNOWN and f.get("error"), "missing file -> UNKNOWN with error, no crash")
        agg = d.diagnose_files([good, bad])
        check(agg["status"] == d.NOT_COMPLETED and len(agg["files"]) == 2, "multi-file overall = last decided file")
        agg = d.diagnose_files([missing, good])
        check(agg["status"] == d.COMPLETED, "unknown file ignored when another decides")
        check(d.diagnose_files([missing])["status"] == d.UNKNOWN, "all-unknown files -> UNKNOWN")
        check("status: COMPLETED" in d.format_summary(agg), "text summary shows status")
        check(d.main([str(good)]) == 0, "CLI exits 0 on completed file")
        check(d.main([str(bad)]) == 1, "CLI exits 1 on not-completed file")
        check(d.main([str(sample)]) == 0, "CLI exits 0 on sample JSONL (COMPLETED)")
        check(d.main([str(sample_bad)]) == 1, "CLI exits 1 on stalled JSONL (NOT_COMPLETED)")
        check(d.main([str(missing)]) == 2, "CLI exits 2 on unknown file")
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = d.main(["--json", str(sample)])
        parsed = json.loads(buf.getvalue())
        check(rc == 0 and parsed["status"] == d.COMPLETED and parsed["last_attempt"]["attempt"] == 3, "--json on sample JSONL parses, COMPLETED, last_attempt 3")
    check(d.main([]) == 2, "CLI exits 2 without files")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
