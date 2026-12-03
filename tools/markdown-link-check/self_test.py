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
import markdown_link_check as m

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
        rc = m.main(args)
    return rc, buf.getvalue()


def pairs(result):
    return [(f["line"], f["status"]) for f in result["findings"]]


def write(td, name, text):
    p = td / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return str(p)


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        write(td, "target.md", "# Target\n")
        write(td, "img.png", "not really an image")
        write(td, "sub/deep.md", "# Deep\n")
        clean = write(td, "clean.md", "# Clean\n\nSee [target](target.md) and ![pic](img.png).\n\nExt [x](https://example.com/a) anchor [y](#section) mail [z](mailto:a@b.c).\n\nRef [r][one].\n\n[one]: target.md \"Title\"\n")
        r = m.check_markdown(clean)
        check(r["ok"] and r["findings"] == [], "clean file with existing local targets and external/anchor links is ok")
        rc, out = cli([clean])
        check(rc == 0 and ": ok," in out and "checked 1 file(s), 0 finding(s)" in out, "CLI exits 0 on a clean file")
        rc, out = cli([clean, "--json"])
        data = json.loads(out)
        check(rc == 0 and data["ok"] is True and data["finding_count"] == 0 and data["file_count"] == 1, "CLI --json exits 0 on a clean file")
        messy = write(td, "messy.md", "# Messy\n\n[missing](nope.md)\n[empty]()\n![gone](gone.png)\n\n[one]: also-missing.md\n[One]: target.md\n[empty-ref]:\n")
        r = m.check_markdown(messy)
        check(pairs(r) == [(3, "missing_target"), (4, "empty_target"), (5, "missing_target"), (7, "missing_target"), (8, "duplicate_link_definition"), (9, "empty_target")], "messy file yields exact line/status findings")
        check(not r["ok"] and len(r["findings"]) == 6, "messy file is not ok with 6 findings")
        rc, out = cli([messy])
        check(rc == 1 and "%s:3: missing_target:" % messy in out and "%s:8: duplicate_link_definition:" % messy in out, "CLI exits 1 and prints file:line findings")
        rc, out = cli([messy, "--json"])
        data = json.loads(out)
        check(rc == 1 and data["ok"] is False and data["finding_count"] == 6, "CLI --json exits 1 with finding_count 6")
        titled = write(td, "titled.md", "[a](target.md \"A title\") and [b](<target.md>) and [c](target.md#part) and [d](target.md?q=1)\n")
        check(m.check_markdown(titled)["ok"], "titled, angle-wrapped, fragment and query targets to an existing file are ok")
        nested = write(td, "sub/page.md", "[deep](deep.md) and [up](../target.md)\n")
        check(m.check_markdown(nested)["ok"], "targets resolve relative to the Markdown file's directory")
        encoded = write(td, "encoded.md", "[sp](with%20space.md)\n")
        write(td, "with space.md", "# Space\n")
        check(m.check_markdown(encoded)["ok"], "percent-encoded target is URL-decoded before existence check")
        code = write(td, "code.md", "# Code\n\n```\n[fake](missing.md)\n```\n\n`[inline](missing2.md)` and [real](target.md)\n")
        check(m.check_markdown(code)["ok"], "links in fenced code blocks and inline code are skipped")
        dup_space = write(td, "dup_space.md", "[my  id]: target.md\n[MY id]: target.md\n")
        r = m.check_markdown(dup_space)
        check(pairs(r) == [(2, "duplicate_link_definition")], "duplicate definition matching is case/whitespace-insensitive")
        missing_file = str(td / "absent.md")
        r = m.check_markdown(missing_file)
        check(pairs(r) == [(1, "unreadable")] and not r["ok"], "missing Markdown file is an unreadable finding")
        rc, out = cli([missing_file, clean])
        check(rc == 1 and "unreadable" in out and "clean.md: ok" in out, "CLI continues past an unreadable file and exits 1")
        agg = m.check_files([clean, messy])
        check(agg["file_count"] == 2 and agg["finding_count"] == 6 and agg["ok"] is False, "check_files aggregates counts across files")
        check("checked 2 file(s), 6 finding(s)" in m.format_result(agg), "format_result prints the aggregate summary")
        rc, out = cli([])
        check(rc == 2 and "usage:" in out, "CLI exits 2 with no arguments")
        rc, out = cli(["--json"])
        check(rc == 2, "CLI exits 2 with --json and no files")
        rc, out = cli([clean, "--json", "--json"])
        check(rc == 2, "CLI exits 2 on duplicated --json")
        rc, out = cli([clean, "--bogus"])
        check(rc == 2, "CLI exits 2 on an unknown flag")
        rc, out = cli([clean, "-x"])
        check(rc == 2, "CLI exits 2 on a short unknown flag")
        try:
            m.check_markdown("")
            check(False, "check_markdown('') raises ValueError")
        except ValueError:
            check(True, "check_markdown('') raises ValueError")
        try:
            m.check_files([])
            check(False, "check_files([]) raises ValueError")
        except ValueError:
            check(True, "check_files([]) raises ValueError")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
