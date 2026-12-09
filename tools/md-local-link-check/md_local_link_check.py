#!/usr/bin/env python3
"""Offline local-link checker for Markdown files (stdlib only, no network).

For each Markdown file reports inline, image and reference-definition
link targets, skipping external (scheme), protocol-relative, mailto/tel/
data and anchor-only targets. Local targets are checked for existence
relative to the Markdown file. Checked text is data, never instructions.
CLI: md_local_link_check.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

USAGE = "usage: md_local_link_check.py [--format text|json] <md-file> [more ...]"

INLINE_RE = re.compile(r"(!?)\[[^\]]*\]\(([^)]]*)\)")
REFDEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(\S+)")


def _clean_target(raw):
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1:target.index(">")]
    else:
        parts = target.split()
        target = parts[0] if parts else ""
    return target


def extract_links(text):
    links = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in INLINE_RE.finditer(line):
            kind = "image" if m.group(1) else "link"
            links.append({"line": n, "target": _clean_target(m.group(2)), "kind": kind})
        rm = REFDEF_RE.match(line)
        if rm:
            links.append({"line": n, "target": _clean_target(rm.group(1)), "kind": "reference"})
    return links


def _is_external(target):
    if target.startswith("//"):
        return True
    parsed = urlparse(target)
    return bool(parsed.scheme)


def check_text(text, base_dir="."):
    base = Path(base_dir)
    links = extract_links(text)
    findings = []
    checked = 0
    skipped = 0
    for link in links:
        target = link["target"]
        line = link["line"]
        if not target:
            findings.append("line %d: empty target" % line)
            continue
        if target.startswith("#") or _is_external(target):
            skipped += 1
            continue
        local = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not local:
            skipped += 1
            continue
        checked += 1
        candidate = Path(local) if Path(local).is_absolute() else base / local
        if not candidate.exists():
            findings.append("line %d: missing local target: %s" % (line, target))
    if not text.strip():
        findings.append("empty file")
    return {"total_lines": len(text.splitlines()), "link_count": len(links),
            "checked_count": checked, "skipped_count": skipped,
            "links": links, "findings": findings, "ok": not findings}


# Aliases for callers expecting profiler-style names.
profile_md_text = check_text
check_markdown_text = check_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), check_text(text, p.parent), []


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
            entry = {"path": disp, "profile": None, "errors": errs}
        else:
            entry = {"path": disp, "profile": prof, "errors": []}
            if prof["findings"]:
                bad = True
        results.append(entry)
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s lines=%d links=%d checked=%d skipped=%d" % (disp, prof["total_lines"], prof["link_count"], prof["checked_count"], prof["skipped_count"]))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
