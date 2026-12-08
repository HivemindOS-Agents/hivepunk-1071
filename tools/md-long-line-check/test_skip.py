#!/usr/bin/env python3
"""Standalone test for the --skip-fences and --skip-urls flags.

Stdlib only, no network. Creates its own fixtures in
a temporary directory at run time and imports only
md_long_line_check from this folder. Run alone here:

    python3 test_skip.py; echo exit=$?

Exits 0 only when every check passes, otherwise 1.
Status when written: UNRUN (no pass claimed).
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import md_long_line_check as mlc

CHECKS = []
LONG = "x" * 121


def check(label, condition, detail=""):
    CHECKS.append((label, bool(condition), str(detail)))


def run_cli(args):
    here = os.path.dirname(os.path.abspath(__file__))
    return subprocess.run(
        [sys.executable, os.path.join(here, "md_long_line_check.py")] + args,
        capture_output=True, text=True)


def lines_of(result):
    return [mlc.format_finding(i) for i in result]


with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "note.md")

    # --skip-fences: a long line inside a fenced block is skipped.
    fenced = "# t\n```\n" + LONG + "\n```\n" + LONG + "\n"
    r = mlc.scan_text(fenced, src)
    check("default still flags both long lines",
          [(i["line"], i["length"]) for i in r] == [(3, 121), (5, 121)], r)
    r = mlc.scan_text(fenced, src, skip_fences=True)
    check("skip_fences hides the line inside the fence",
          lines_of(r) == ["LONG_LINE %s:5:121" % src], lines_of(r))

    # The fence lines themselves are never checked.
    long_fence = "`" * 130 + "\n" + LONG + "\n" + "`" * 130 + "\n"
    r = mlc.scan_text(long_fence, src, skip_fences=True)
    check("long fence lines are not checked",
          lines_of(r) == ["LONG_LINE %s:2:121" % src], lines_of(r))

    # Tilde fences work and do not close backtick fences.
    tildes = "~~~\n" + LONG + "\n~~~\n"
    r = mlc.scan_text(tildes, src, skip_fences=True)
    check("tilde fence skips its block", r == [], r)
    mixed = "```\n~~~\n" + LONG + "\n~~~\n```\n"
    r = mlc.scan_text(mixed, src, skip_fences=True)
    check("tilde line does not close a backtick fence", r == [], r)

    # A closing fence must be at least as long as the opener.
    short_close = "````\n" + LONG + "\n```\n" + LONG + "\n````\n"
    r = mlc.scan_text(short_close, src, skip_fences=True)
    check("short fence line does not close a long fence",
          lines_of(r) == ["LONG_LINE %s:4:121" % src], lines_of(r))

    # A closing fence may carry trailing spaces; text after it does not close.
    spaced_close = "```\n" + LONG + "\n```   \n" + LONG + "\n"
    r = mlc.scan_text(spaced_close, src, skip_fences=True)
    check("closing fence with trailing spaces closes",
          lines_of(r) == ["LONG_LINE %s:4:121" % src], lines_of(r))
    text_close = "```\n" + LONG + "\n``` not a close\n" + LONG + "\n"
    r = mlc.scan_text(text_close, src, skip_fences=True)
    check("fence line with trailing text does not close",
          lines_of(r) == [], lines_of(r))

    # A two-character run is not a fence.
    two = "``\n" + LONG + "\n``\n"
    r = mlc.scan_text(two, src, skip_fences=True)
    check("two backticks are not a fence",
          lines_of(r) == ["LONG_LINE %s:2:121" % src], lines_of(r))

    # An unclosed fence skips to end of file.
    unclosed = "```\n" + LONG + "\n" + LONG + "\n"
    r = mlc.scan_text(unclosed, src, skip_fences=True)
    check("unclosed fence skips to end of file", r == [], r)

    # --skip-urls: only a line that is exactly one bare URL is skipped.
    url = "https://example.com/" + "a" * 110
    r = mlc.scan_text(url + "\n", src)
    check("default still flags a long URL", len(r) == 1, r)
    r = mlc.scan_text(url + "\n", src, skip_urls=True)
    check("skip_urls hides a bare URL", r == [], r)
    r = mlc.scan_text("  " + url + "  \n", src, skip_urls=True)
    check("skip_urls tolerates surrounding spaces", r == [], r)
    r = mlc.scan_text("see " + url + "\n", src, skip_urls=True)
    check("skip_urls keeps a line with text before the URL", len(r) == 1, r)
    r = mlc.scan_text(url + " and more\n", src, skip_urls=True)
    check("skip_urls keeps a line with text after the URL", len(r) == 1, r)
    r = mlc.scan_text("ftp://" + "a" * 120 + "\n", src, skip_urls=True)
    check("skip_urls does not hide a non-http scheme", len(r) == 1, r)
    r = mlc.scan_text("http://example.com/a b" + "c" * 100 + "\n", src,
                      skip_urls=True)
    check("skip_urls keeps a URL with a space", len(r) == 1, r)

    # Both flags together.
    both = "```\n" + LONG + "\n```\n" + url + "\n" + LONG + "\n"
    r = mlc.scan_text(both, src, skip_fences=True, skip_urls=True)
    check("both flags leave only the plain long line",
          lines_of(r) == ["LONG_LINE %s:5:121" % src], lines_of(r))
    r = mlc.scan_text(both, src, skip_fences=True)
    check("skip_fences alone still flags the URL",
          lines_of(r) == ["LONG_LINE %s:4:%d" % (src, len(url)),
                          "LONG_LINE %s:5:121" % src], lines_of(r))

    # parse_args accepts the flags anywhere, keeps defaults off.
    check("parse_args defaults keep both flags off",
          mlc.parse_args(["a.md"]) == (["a.md"], 120, False, False),
          mlc.parse_args(["a.md"]))
    check("parse_args reads --skip-fences",
          mlc.parse_args(["--skip-fences", "a.md"]) == (["a.md"], 120, True, False),
          mlc.parse_args(["--skip-fences", "a.md"]))
    check("parse_args reads --skip-urls after the file",
          mlc.parse_args(["a.md", "--skip-urls"]) == (["a.md"], 120, False, True),
          mlc.parse_args(["a.md", "--skip-urls"]))
    check("parse_args reads both with --max",
          mlc.parse_args(["--max=5", "--skip-urls", "--skip-fences", "a.md"])
          == (["a.md"], 5, True, True),
          mlc.parse_args(["--max=5", "--skip-urls", "--skip-fences", "a.md"]))
    check("parse_args still rejects a bare option-like arg",
          mlc.parse_args(["--skip"]) is None, mlc.parse_args(["--skip"]))
    check("parse_args still rejects no files",
          mlc.parse_args(["--skip-fences"]) is None,
          mlc.parse_args(["--skip-fences"]))

    # CLI end to end on real temp files.
    fpath = os.path.join(tmp, "fenced.md")
    with open(fpath, "w", encoding="utf-8") as fh:
        fh.write(fenced)
    upath = os.path.join(tmp, "url.md")
    with open(upath, "w", encoding="utf-8") as fh:
        fh.write(url + "\n")

    proc = run_cli([fpath])
    check("CLI default exits 1 on fenced file", proc.returncode == 1, proc.returncode)
    proc = run_cli(["--skip-fences", fpath])
    check("CLI --skip-fences exits 1 for the outside line",
          proc.returncode == 1 and proc.stdout.strip().endswith(":5:121"),
          (proc.returncode, proc.stdout))
    proc = run_cli([upath])
    check("CLI default exits 1 on URL file", proc.returncode == 1, proc.returncode)
    proc = run_cli(["--skip-urls", upath])
    check("CLI --skip-urls exits 0 on URL-only file", proc.returncode == 0, proc.returncode)
    check("CLI --skip-urls prints the ok line", "ok:" in proc.stdout, proc.stdout)
    proc = run_cli(["--skip-urls", fpath])
    check("CLI --skip-urls exits 1 on fenced file", proc.returncode == 1, proc.returncode)
    check("CLI flag runs print no traceback", "Traceback" not in proc.stderr, proc.stderr)
    proc = run_cli(["--skip-fences", "--skip-urls", fpath])
    check("CLI both flags exits 1 for the plain line", proc.returncode == 1, proc.returncode)
    proc = run_cli(["--skip-urls", os.path.join(tmp, "missing.md")])
    check("CLI missing file with a flag still exits 1", proc.returncode == 1, proc.returncode)
    check("CLI missing file with a flag prints ERROR",
          proc.stdout.startswith("ERROR"), proc.stdout)
    check("CLI missing file with a flag prints no traceback",
          "Traceback" not in proc.stderr, proc.stderr)
    proc = run_cli(["--skip-fences"])
    check("CLI flag with no files exits 2", proc.returncode == 2, proc.returncode)
    check("CLI flag with no files prints usage", "usage:" in proc.stdout, proc.stdout)

for label, ok, detail in CHECKS:
    print(("ok: " if ok else "FAIL: ") + label + ("" if ok else " -- got " + detail))

passed = sum(1 for _, ok, _ in CHECKS if ok)
print("Results: %d/%d checks passed" % (passed, len(CHECKS)))
sys.exit(0 if passed == len(CHECKS) else 1)
