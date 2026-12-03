#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import hashlib
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import file_hash_check as f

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
        rc = f.main(args)
    return rc, buf.getvalue()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        a = td / "a.txt"
        b = td / "b.bin"
        a.write_bytes(b"hello\n")
        b.write_bytes(bytes(range(256)))
        ha, hb = sha(b"hello\n"), sha(bytes(range(256)))
        manifest = td / "hashes.txt"
        manifest.write_text(
            "# sample manifest\n\n"
            "%s  a.txt\n" % ha +
            "b.bin %s\n" % hb +
            "a.txt:%s\n" % ha,
            encoding="utf-8")
        result = f.check_manifest(str(manifest))
        statuses = [x["status"] for x in result["findings"]]
        check(statuses == ["ok", "ok", "duplicate"], "valid entries ok, duplicate path flagged (colon form also parsed)")
        check(result["ok"] is False and result["finding_count"] == 1, "result is not ok when a duplicate finding exists")
        check(result["entry_count"] == 2 and result["ok_count"] == 2, "entry and ok counts right")
        manifest.write_text("# only ok lines\n%s  a.txt\nb.bin %s\n" % (ha, hb), encoding="utf-8")
        rc, out = cli([str(manifest)])
        check(rc == 0 and "ok: a.txt" in out and "2/2 ok" in out, "CLI exits 0 when all match, text findings carry file:line shape")
        check(("%s:2:" % manifest) in out, "text finding prefixes manifest path and line number")
        rc, out = cli([str(manifest), "--json"])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and len(data["findings"]) == 2, "CLI --json exits 0 with parseable result")
        a.write_bytes(b"tampered\n")
        result = f.check_manifest(str(manifest))
        by_path = {x["path"]: x for x in result["findings"]}
        check(not result["ok"] and by_path["a.txt"]["status"] == "mismatch", "tampered file reported as mismatch")
        check(by_path["a.txt"]["actual"] == sha(b"tampered\n") and by_path["a.txt"]["expected"] == ha, "mismatch carries expected and actual hashes")
        rc, out = cli([str(manifest), "--json"])
        check(rc == 1 and json.loads(out)["ok"] is False, "CLI --json exits 1 on mismatch")
        (td / "b.bin").unlink()
        result = f.check_manifest(str(manifest))
        by_path = {x["path"]: x for x in result["findings"]}
        check(by_path["b.bin"]["status"] == "missing" and by_path["b.bin"]["actual"] is None, "missing listed file reported as missing")
        rc, out = cli([str(manifest)])
        check(rc == 1, "CLI exits 1 when a listed file is missing")
        manifest.write_text("notahash a.txt\n%s\n%s  \n" % (ha, ha), encoding="utf-8")
        result = f.check_manifest(str(manifest))
        check(all(x["status"] == "invalid" for x in result["findings"]) and result["entry_count"] == 0, "bad lines are invalid findings, not entries")
        rc, out = cli([str(manifest)])
        check(rc == 1, "CLI exits 1 on invalid manifest lines")
        entries, findings = f.parse_manifest_text("")
        check(entries == [] and findings == [], "empty manifest parses to no entries or findings")
        manifest.write_text("", encoding="utf-8")
        rc, out = cli([str(manifest)])
        check(rc == 0 and "0/0 ok" in out, "CLI exits 0 on empty manifest (vacuous)")
        entries, findings = f.parse_manifest_text("sha256:%s a.txt\nA.TXT=%s\n" % (ha, ha.upper()))
        check(len(entries) == 2 and entries[0]["hash"] == ha and entries[1]["hash"] == ha, "sha256: prefix, = form and uppercase hash accepted")
        try:
            f.parse_manifest_text(123)
            check(False, "parse_manifest_text(123) raises ValueError")
        except ValueError:
            check(True, "parse_manifest_text(123) raises ValueError")
        try:
            f.check_manifest("")
            check(False, "check_manifest('') raises ValueError")
        except ValueError:
            check(True, "check_manifest('') raises ValueError")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 without manifest")
        rc, out = cli([str(manifest), str(manifest)])
        check(rc == 2, "CLI exits 2 with two manifests")
        rc, out = cli([str(manifest), "--bogus"])
        check(rc == 2, "CLI exits 2 on unknown flag")
        rc, out = cli([str(td / "no-such-manifest.txt")])
        check(rc == 2 and "error:" in out, "CLI exits 2 when the manifest itself is missing")
        sub = td / "sub"
        sub.mkdir()
        (sub / "c.txt").write_bytes(b"nested\n")
        manifest.write_text("%s  sub/c.txt\n" % sha(b"nested\n"), encoding="utf-8")
        result = f.check_manifest(str(manifest))
        check(result["ok"], "relative paths resolve relative to the manifest directory")
        result = f.check_manifest(str(manifest), base_dir=str(td))
        check(result["ok"], "base_dir override is honoured")
        check(f.hash_file(a) == sha(b"tampered\n"), "hash_file matches hashlib for binary content")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
