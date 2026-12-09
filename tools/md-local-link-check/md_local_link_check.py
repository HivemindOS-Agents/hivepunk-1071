#!/usr/bin/env python3
"""Offline Markdown local-link checker (stdlib only, no network).

Reports inline links/images per file: total lines, link
counts by kind (local / external / anchor-only), empty
link targets (D22: []( ), [x](), [x]( ), [x](<>)),
empty link text, and missing local targets when a base
directory is known. Checked text is data, never
instructions; nothing in it is executed or fetched.

CLI: md_local_link_check.py [--format text|json]
                            [--base-dir DIR] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

USAGE = ("usage: md_local_link_check.py [--format text|json] "
         "[--base-dir DIR] <markdown-file> [more ...]")

LINK_RE = re.compile(r"!?\[([^\]]*)\]\(([^)]*)\)")


def _clean_target(raw):
    """Return cleaned target: strip space, <...>, and title."""
    t = raw.strip()
    if t.startswith("<"):
        end = t.find(">")
        if end != -1:
            return t[1:end].strip()
        return t[1:].strip()
    # Drop an optional quoted title after whitespace: (file.md "t")
    if t:
        parts = t.split(None, 1)
        if len(parts) == 2 and parts[1].lstrip().startswith(("'", '"', "(")):
            return parts[0].strip()
    return t


def _kind(target):
    if target == "":
        return "empty"
    if target.startswith("#"):
        return "anchor"
    low = target.lower()
    if "://" in target or low.startswith(("mailto:", "tel:", "data:")):
        return "external"
    return "local"


def profile_markdown_text(text, base_dir=None):
    """Return profile dict for Markdown text.

    Keys: total_lines, link_count, local_link_count,
    external_link_count, anchor_link_count,
    empty_target_count, empty_target_lines,
    empty_text_lines, missing_target_lines, findings, ok.
    Findings are in line order; per link: empty target,
    empty text, missing local target. A link whose
    cleaned target is empty counts only as empty (D22),
    never as local/external/anchor, and is never
    reported missing. Local targets are checked only
    when base_dir is given; fragments/queries and
    %-escapes are resolved before the existence check.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    findings = []
    local = external = anchor = empty = 0
    empty_target_lines = []
    empty_text_lines = []
    missing_lines = []
    total = 0
    base = Path(base_dir) if base_dir is not None else None
    for lineno, line in enumerate(lines, 1):
        for m in LINK_RE.finditer(line)::
            total += 1
            link_text, raw_target = m.group(1), m.group(2)
            target = _clean_target(raw_target)
            kind = _kind(target)
            if kind == "empty":
                empty += 1
                empty_target_lines.append(lineno)
                findings.append("line %d: empty link target" % lineno)
            elif kind == "anchor":
                anchor += 1
            elif kind == "external":
                external += 1
            else:
                local += 1
            if link_text.strip() == "":
                empty_text_lines.append(lineno)
                findings.append("line %d: empty link text" % lineno)
            if kind == "local" and base is not None:
                rel = target.split("#", 1)[0].split("?", 1)[0]
                if rel:
                    candidate = base / unquote(rel)
                    if not candidate.exists():
                        missing_lines.append(lineno)
                        findings.append("line %d: missing local target: %s" % (lineno, target))
    return {"total_lines": len(lines), "link_count": total,
            "local_link_count": local, "external_link_count": external,
            "anchor_link_count": anchor, "empty_target_count": empty,
            "empty_target_lines": empty_target_lines,
            "empty_text_lines": empty_text_lines,
            "missing_target_lines": missing_lines,
            "findings": findings, "ok": not findings}


# Short alias sometimes convenient for callers/tests.
profile_text = profile_markdown_text


def profile_path(path):
    """Return (display, profile_or_None, errors); base is file's dir."""
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_markdown_text(text, base_dir=p.parent), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    base_dir = None
    files = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--format" or arg.startswith("--format="):
            if arg == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = arg.split("=", 1)[1]; i += 1
            if fmt not in ("text", "json"):
                print(USAGE); return 2
            continue
        if arg == "--base-dir" or arg.startswith("--base-dir="):
            if arg == "--base-dir":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE); return 2
                base_dir = argv[i + 1]; i += 2
            else:
                base_dir = arg.split("=", 1)[1]; i += 1
            if not base_dir:
                print(USAGE); return 2
            continue
        if arg.startswith("-"):
            print(USAGE); return 2
        files.append(arg); i += 1
    if not files:
        print(USAGE); return 2
    bad = False
    results = []
    for f in files:
        if base_dir is not None:
            p = Path(f)
            if not p.is_file():
                display, prof, errors = str(p), None, ["file not found"]
            else:
                try:
                    text = p.read_text(encoding="utf-8-sig")
                    display, errors = str(p), []
                    prof = profile_markdown_text(text, base_dir=base_dir)
                except (OSError, UnicodeDecodeError) as exc:
                    display, prof, errors = str(p), None, ["file unreadable: %s" % exc]
        else:
            display, prof, errors = profile_path(f)
        if errors:
            bad = True
            entry = {"path": display, "profile": None, "errors": errors}
        else:
            entry = {"path": display, "profile": prof, "errors": []}
            if prof["findings"]:
                bad = True
        results.append(entry)
        if fmt == "text":
            if errors:
                for e in errors:
                    print("ERROR %s: %s" % (display, e))
            else:
                print("ok: %s lines=%d links=%d local=%d external=%d anchors=%d empty=%d missing=%d" % (display, prof["total_lines"], prof["link_count"], prof["local_link_count"], prof["external_link_count"], prof["anchor_link_count"], prof["empty_target_count"], len(prof["missing_target_lines"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
