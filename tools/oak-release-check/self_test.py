#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oak_release_check as o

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


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = o.main(args)
    return rc, buf.getvalue()


def main():
    check(o.PINNED_COMMIT == "edd889b3fdd0a0964533086d21d3e66d6801219b", "pinned commit constant")
    check(o.EXPECTED_PACKAGE == "@oakagentkit/addon", "expected package constant")
    DISC = "Unofficial Oak release. Not affiliated.\nLine two.\n"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        def write(name, data, binary=False):
            p = td / name
            p.write_bytes(data) if binary else p.write_text(data, encoding="utf-8")
            return p
        exp = write("expected.txt", DISC)
        good = write("good.json", json.dumps({
            "name": "@oakagentkit/addon", "version": "0.0.0",
            "commit": o.PINNED_COMMIT, "disclosure": DISC}))
        r = o.check_file(str(good), DISC)
        check(r["ok"] is True and r["error"] is None and r["finding_count"] == 0, "JSON exact match ok")
        check("ok:" in o.format_result(r), "exact match message")
        diff = write("diff.json", json.dumps({
            "name": "@oakagentkit/addon", "commit": o.PINNED_COMMIT,
            "disclosure": DISC.replace("Unofficial", "Official")}))
        r = o.check_file(str(diff), DISC)
        check(r["ok"] is False and r["findings"][0]["type"] == "disclosure_mismatch", "disclosure wording mismatch flagged")
        ws = write("ws.json", json.dumps({"name": "@oakagentkit/addon", "disclosure": DISC + " "}))
        r = o.check_file(str(ws), DISC)
        check(r["ok"] is False, "trailing space is a mismatch (exact, no stripping)")
        wrong_name = write("wrong.json", json.dumps({"name": "@other/pkg", "disclosure": DISC}))
        r = o.check_file(str(wrong_name), DISC)
        check(r["ok"] is False and any(f["type"] == "name_mismatch" for f in r["findings"]), "name mismatch flagged")
        wrong_commit = write("commit.json", json.dumps({
            "name": "@oakagentkit/addon", "commit": "0" * 40, "disclosure": DISC}))
        r = o.check_file(str(wrong_commit), DISC)
        check(r["ok"] is False and any(f["type"] == "commit_mismatch" for f in r["findings"]), "commit mismatch flagged")
        no_commit = write("nocommit.json", json.dumps({"name": "@oakagentkit/addon", "disclosure": DISC}))
        r = o.check_file(str(no_commit), DISC)
        check(r["ok"] is True, "absent commit field not flagged")
        txt = write("saved.txt", DISC)
        r = o.check_file(str(txt), DISC)
        check(r["ok"] is True and r["format"] == "text", "plain-text saved read exact match")
        txt2 = write("saved2.txt", DISC.rstrip("\n"))
        r = o.check_file(str(txt2), DISC)
        check(r["ok"] is False, "plain-text missing final newline is a mismatch")
        empty = write("empty.txt", "")
        r = o.check_file(str(empty), DISC)
        check(r["ok"] is False and r["findings"][0]["type"] == "disclosure_mismatch", "empty saved read mismatches non-empty expected")
        r = o.check_file(str(empty), "")
        check(r["ok"] is True, "empty expected matches empty saved read")
        badjson = write("bad.json", "{not json")
        r = o.check_file(str(badjson), DISC)
        check(r["ok"] is False and r["error"] is not None, "invalid JSON reported as error")
        nodisc = write("nodisc.json", json.dumps({"name": "@oakagentkit/addon"}))
        r = o.check_file(str(nodisc), DISC)
        check(r["ok"] is False and "disclosure" in r["error"], "JSON missing disclosure reported as error")
        r = o.check_file(str(td / "missing.json"), DISC)
        check(r["ok"] is False and r["error"] is not None, "missing file error")
        binf = write("bin.json", b"\xff\xfe", binary=True)
        r = o.check_file(str(binf), DISC)
        check(r["ok"] is False and r["error"] is not None, "invalid UTF-8 error")
        r = o.check_file(str(td), DISC)
        check(r["ok"] is False and r["error"] is not None, "directory error")
        for bad, label in [(None, "None expected"), (123, "int expected")]:
            try:
                o.check_read({"format": "text", "disclosure": DISC}, bad)
                check(False, "%s raises ValueError" % label)
            except ValueError:
                check(True, "%s raises ValueError" % label)
        try:
            o.check_read({"format": "text"}, DISC)
            check(False, "saved without disclosure raises ValueError")
        except ValueError:
            check(True, "saved without disclosure raises ValueError")
        r = o.check_read({"format": "text", "disclosure": DISC}, DISC, pinned_commit="abc123")
        check(r["ok"] is True and r["pinned_commit"] == "abc123", "commit override honoured")
        rc, out = cli([str(good), "--disclosure-file", str(exp)])
        check(rc == 0 and "ok:" in out, "CLI exact match exits 0")
        rc, out = cli(["--json", str(good), "--disclosure-file", str(exp)])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and data["pinned_commit"] == o.PINNED_COMMIT, "CLI --json parses")
        rc, out = cli([str(diff), "--disclosure-file", str(exp)])
        check(rc == 1 and "disclosure_mismatch" in out, "CLI mismatch exits 1")
        rc, out = cli([str(td / "missing.json"), "--disclosure-file", str(exp)])
        check(rc == 1 and "error:" in out, "CLI unreadable exits 1")
        rc, out = cli([str(good), "--disclosure-file", str(td / "nope.txt")])
        check(rc == 1 and "missing_expected_disclosure" in out, "CLI missing expected disclosure exits 1")
        rc, out = cli([str(good)])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without --disclosure-file")
        rc, out = cli([])
        check(rc == 2, "CLI exits 2 without path")
        rc, out = cli([str(good), str(txt), "--disclosure-file", str(exp)])
        check(rc == 2, "CLI exits 2 with two paths")
        rc, out = cli([str(good), "--disclosure-file"])
        check(rc == 2, "CLI exits 2 on --disclosure-file without value")
        rc, out = cli([str(txt), "--disclosure-file", str(exp), "--commit", "abc123"])
        check(rc == 0, "CLI --commit override exits 0 on matching text read")
        rc, out = cli([str(good), "--disclosure-file", str(exp), "--commit", "abc123"])
        check(rc == 1 and "commit_mismatch" in out, "CLI --commit override exits 1 on JSON read with pinned commit")
        rc, out = cli(["--bogus", str(good), "--disclosure-file", str(exp)])
        check(rc == 2, "CLI exits 2 on unknown flag")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
