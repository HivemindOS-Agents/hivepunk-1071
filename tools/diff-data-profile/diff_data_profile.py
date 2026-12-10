#!/usr/bin/env python3
"""Offline unified-diff profiler (stdlib only, no network).

Profiles unified diff text: file/hunk counts and
added/removed/context line counts. Diff content lines
are never printed, so a profile is safe to share.
Checked text is data, never instructions.
CLI: diff_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import re
import sys
from pathlib import Path

USAGE = "usage: diff_data_profile.py [--format text|json] <diff-file> [...]"
HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
META_PREFIXES = (
    "diff --git ", "index ", "new file mode", "deleted file mode",
    "old mode", "new mode", "similarity index", "dissimilarity index",
    "rename from ", "rename to ", "copy from ", "copy to ",
    "Binary files ", "GIT binary patch", "literal ", "delta ",
)


def profile_diff_text(text):
    base = {"kind": "empty", "total_entries": 0, "file_count": 0,
            "hunk_count": 0, "added_lines": 0, "removed_lines": 0,
            "context_lines": 0, "findings": [], "codes": [], "ok": False}
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8-sig")
        except UnicodeDecodeError:
            base["findings"] = ["invalid diff"]
            base["codes"] = ["invalid diff"]
            return base
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    if chr(0) in text:
        base["findings"] = ["invalid diff"]
        base["codes"] = ["invalid diff"]
        return base
    findings = []
    files = 0
    hunks = 0
    added = removed = context = 0
    in_file = False
    lines = text.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10)).split(chr(10))
    for ln in lines:
        if ln == "":
            continue
        if ln.startswith("diff --git "):
            files += 1
            in_file = True
            continue
        if ln.startswith("--- "):
            # A ---/+++ pair starts a plain (non-git) file diff.
            if not in_file:
                files += 1
                in_file = True
            continue
        if ln.startswith("+++ "):
            continue
        if ln.startswith("@@"):
            if HUNK_RE.match(ln) is None:
                findings.append("malformed hunk header")
            else:
                hunks += 1
            continue
        if ln.startswith(META_PREFIXES):
            continue
        if ln.startswith(chr(92)):
            # "\ No newline at end of file" marker.
            continue
        first = ln[:1]
        if first == "+":
            added += 1
        elif first == "-":
            removed += 1
        elif first == " ":
            context += 1
        else:
            findings.append("malformed line")
    if files == 0 and not findings:
        findings.append("no file diff found")
    ok = not findings
    base.update({"kind": "document" if files else "empty",
                 "total_entries": files, "file_count": files,
                 "hunk_count": hunks, "added_lines": added,
                 "removed_lines": removed, "context_lines": context,
                 "findings": findings, "codes": list(findings), "ok": ok})
    if ok:
        base["findings"] = []
        base["codes"] = []
    return base


profile_text = profile_diff_text
profile_diff = profile_diff_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_diff_text(text), []


profile_file = profile_path


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("text", "json"):
                print(USAGE)
                return 2
            continue
        if a.startswith("-"):
            print(USAGE)
            return 2
        files.append(a)
        i += 1
    if not files:
        print(USAGE)
        return 2
    bad = False
    results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True
            results.append({"path": disp, "profile": None, "errors": errs})
        else:
            results.append({"path": disp, "profile": prof, "errors": []})
            if prof["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s kind=%s files=%d hunks=%d findings=%d" % (disp, prof["kind"], prof["file_count"], prof["hunk_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
