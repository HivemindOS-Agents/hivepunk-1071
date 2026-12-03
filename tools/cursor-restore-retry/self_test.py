#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only.
Creates the two fixtures (completed, incomplete) in a temp dir,
checks library + CLI against them, and exercises edge cases.
"""
import io, json, sys, tempfile
from contextlib import redirect_stdout
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cursor_restore_check as c

CHECKS = PASSED = 0
COMPLETED = """source saved-export 2026-12-03 cursor login restore log
cursor-restore retry attempt 1
marker sync-started
cursor-restore retry attempt 2
marker sync-done
cursor-restore completed
"""
INCOMPLETE = """source saved-export 2026-12-03 cursor login restore log
cursor-restore retry attempt 1
marker sync-started
cursor-restore incomplete
"""

def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1; PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)

def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()

def codes(r): return [f["code"] for f in r["findings"]]

def main():
    p = c.parse_log(COMPLETED)
    check(p["completed"] is True and p["retry_count"] == 2 and p["max_attempt"] == 2 and p["last_marker"] == "sync-done" and p["source"].startswith("saved-export"), "parse completed fixture")
    r = c.check_text(COMPLETED, "completed.log")
    check(r["ok"] and r["findings"] == [] and r["completed"] is True, "completed fixture is clean via check_text")
    check(r["_provenance"]["source"]["value"].startswith("saved-export") and r["_provenance"]["completed"]["value"] == "true" and r["_provenance"]["last_marker"]["value"] == "sync-done", "completed fixture provenance fields")
    r2 = c.check_text(INCOMPLETE, "incomplete.log")
    check(r2["completed"] is False and "restore_incomplete" in codes(r2) and not r2["ok"], "incomplete fixture flagged restore_incomplete")
    check(r2["retry_count"] == 1 and r2["last_marker"] == "sync-started", "incomplete fixture retry/last_marker")
    check(codes(c.check_text("", "empty.log")) == ["empty_file", "missing_completion_marker", "no_marker"], "empty log findings")
    r3 = c.check_text("hello world\n", "plain.log")
    check(r3["completed"] is None and "missing_completion_marker" in codes(r3) and "no_marker" in codes(r3) and r3["_provenance"]["source"]["value"] == "UNKNOWN", "plain log: missing markers, source UNKNOWN")
    r4 = c.parse_log("MARKER=final-1\nlogin restore completed\n")
    check(r4["last_marker"] == "final-1" and r4["completed"] is True, "MARKER= form and login completed")
    # last status wins
    check(c.parse_log("cursor-restore completed\ncursor-restore incomplete\n")["completed"] is False, "later incomplete overrides completed")
    check(c.parse_log("cursor-restore incomplete\ncursor-restore completed\n")["completed"] is True, "later completed overrides incomplete")
    check(c.parse_log("retry 3\nretry attempt 5\n")["retry_count"] == 2, "retry forms counted")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        cf = td / "completed.log"; cf.write_text(COMPLETED, encoding="utf-8")
        inf = td / "incomplete.log"; inf.write_text(INCOMPLETE, encoding="utf-8")
        check(c.check_file(str(cf))["ok"], "completed fixture clean via check_file")
        rc, out = cli([str(cf), "--json"])
        check(rc == 0 and json.loads(out)["ok"] is True and json.loads(out)["last_marker"] == "sync-done", "CLI --json completed exits 0")
        rc, out = cli([str(inf), "--json"])
        check(rc == 1 and json.loads(out)["ok"] is False and "restore_incomplete" in codes(json.loads(out)), "CLI --json incomplete exits 1")
        rc, out = cli([str(cf)])
        check(rc == 0 and "completed: True" in out, "CLI text completed")
        rc, out = cli([str(td / "missing.log")])
        check(rc == 1 and "unreadable" in out, "CLI exits 1 on unreadable file")
        bad = td / "bad.log"; bad.write_bytes(b"\xff\xfe binary")
        rc, out = cli([str(bad)])
        check(rc == 1 and "not_utf8" in out, "CLI exits 1 on non-UTF8 file")
        check(cli([])[0] == 2, "CLI exits 2 with no arguments")
        check(cli([str(cf), "--json", "--json"])[0] == 2, "CLI exits 2 on duplicated --json")
        check(cli([str(cf), "--bogus"])[0] == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1

if __name__ == "__main__":
    sys.exit(main())
