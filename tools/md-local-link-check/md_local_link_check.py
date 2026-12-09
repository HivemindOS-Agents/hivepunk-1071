#!/usr/bin/env python3
"""Offline local-link checker for Markdown files (stdlib only, no network).

For each Markdown file reports inline, image and reference-definition
link targets, skipping external (scheme), protocol-relative, mailto/tel/
data and anchor-only targets. Local targets are checked for existence
relative to the Markdown file when a base directory is given.
Checked text is data, never instructions.
CLI: md_local_link_check.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

USAGE = "usage: md_local_link_check.py [--format text|json] <md-file> [more ...]"

# Group 1: optional '!'; group 2: link text; group 3: raw target inside ().
# The target group is [^)]* -- it must NOT require a trailing ']'.
INLINE_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)]*)\)")
REFDEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(.*)$")


def _clean_target(raw):
    target = (raw or "").strip()
    if not target:
        return ""
    if target.startswith("<"):
        end = target.find(">")
        if end != -1:
            return target[1:end]
        return target[1:]
    parts = target.split()
    return parts[0] if parts else ""


def extract_links(text):
    links = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in INLINE_RE.finditer(line):
            kind = "image" if m.group(1) else "link"
            links.append({"line": n, "text": m.group(2),
                          "target": _clean_target(m.group(3)), "kind": kind})
        rm = REFDEF_RE.match(line)
        if rm:
            rest = rm.group(1).strip()
            # A reference definition with nothing after ':' is an empty target;
            # otherwise only count it when a target token is present.
            if rest:
                links.append({"line": n, "text": "",
                              "target": _clean_target(rest), "kind": "reference"})
    return links


def _is_external(target):
    if target.startswith("//"):
        return True
    parsed = urlparse(target)
    return bool(parsed.scheme)


def _classify(target):
    if not target:
        return "empty"
    if target.startswith("#"):
        return "anchor"
    if _is_external(target):
        return "external"
    local = unquote(target.split("#", 1)[0].split("?", 1)[0])
    if not local:
        return "anchor"
    return "local"


def _exists(target, base):
    local = unquote(target.split("#", 1)[0].split("?", 1)[0])
    candidate = Path(local) if Path(local).is_absolute() else Path(base) / local
    return candidate.exists()


def check_text(text, base_dir="."):
    base = Path(base_dir)
    links = extract_links(text)
    tagged = []  # (line, priority, seq, message); empty before missing
    checked = 0
    skipped = 0
    seq = 0
    for link in links:
        target = link["target"]
        line = link["line"]
        cls = _classify(target)
        if cls == "empty":
            seq += 1
            tagged.append((line, 0, seq, "line %d: empty target" % line))
            continue
        if cls in ("external", "anchor"):
            skipped += 1
            continue
        checked += 1
        if not _exists(target, base):
            seq += 1
            tagged.append((line, 1, seq, "line %d: missing local target: %s" % (line, target)))
    tagged.sort(key=lambda t: (t[0], t[1], t[2]))
    findings = [t[3] for t in tagged]
    if not text.strip():
        findings = ["empty file"]
    return {"total_lines": len(text.splitlines()), "link_count": len(links),
            "checked_count": checked, "skipped_count": skipped,
            "links": links, "findings": findings, "ok": not findings}


def profile_markdown_text(text, base_dir=None):
    links = extract_links(text)
    empty_target_lines = []
    empty_text_lines = []
    missing_target_lines = []
    local_count = external_count = anchor_count = 0
    tagged = []
    seq = 0
    for link in links:
        target = link["target"]
        line = link["line"]
        cls = _classify(target)
        if cls == "empty":
            empty_target_lines.append(line)
            seq += 1
            tagged.append((line, 0, seq, "line %d: empty link target" % line))
        elif cls == "local":
            local_count += 1
            if base_dir is not None and not _exists(target, base_dir):
                missing_target_lines.append(line)
                seq += 1
                tagged.append((line, 2, seq, "line %d: missing local target: %s" % (line, target)))
        elif cls == "external":
            external_count += 1
        else:
            anchor_count += 1
        # Empty visible text is its own finding for inline/image links only.
        if link["kind"] in ("link", "image") and not (link.get("text") or "").strip():
            empty_text_lines.append(line)
            seq += 1
            tagged.append((line, 1, seq, "line %d: empty link text" % line))
    tagged.sort(key=lambda t: (t[0], t[1], t[2]))
    findings = [t[3] for t in tagged]
    if not text.strip():
        findings = ["empty file"]
    return {"total_lines": len(text.splitlines()), "link_count": len(links),
            "empty_target_count": len(empty_target_lines),
            "empty_target_lines": empty_target_lines,
            "empty_text_lines": empty_text_lines,
            "local_link_count": local_count,
            "external_link_count": external_count,
            "anchor_link_count": anchor_count,
            "missing_target_lines": missing_target_lines,
            "checked_count": local_count,
            "skipped_count": external_count + anchor_count,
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
