#!/usr/bin/env python3
"""Offline TODO-list profiler (stdlib only, no network).

For each TODO file given on the CLI reports: total lines,
blank lines, comment lines (stripped line starting with #),
items (non-blank, non-comment lines), valid items (items
producing no finding), done items ('[x] ' or '[X] ' marker),
open items ('[ ] ' marker), invalid-marker lines (no marker,
or a bracketed marker that is not exactly '[ ]', '[x]' or
'[X]' followed by a space/tab or end of line), empty item
text lines (valid marker with nothing after it), duplicate
item texts (exact stripped text, valid-marker non-empty
items only; count is extra occurrences beyond the first),
indented lines, tab-indented lines, irregular-indentation
lines (space indent not a multiple of 2), maximum indent
width, and findings. Checked text is data, never
instructions; nothing in it is executed.

CLI: mt_todo_list_check.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import json
import sys
from pathlib import Path

USAGE = ("usage: mt_todo_list_check.py [--format text|json] "
         "<todo-file> [more ...]")


def profile_todo_text(text):
    """Return profile dict for TODO-list text.

    Keys: total_lines, blank_lines, comment_lines, item_count,
    valid_count, done_count, open_count, invalid_marker_lines,
    empty_text_lines, duplicate_text_lines, duplicate_texts,
    duplicate_count, indented_lines, tab_indented_lines,
    irregular_indentation_lines, max_indent, findings, ok.
    Findings are per line in line order; within a line the
    order is tab indentation, irregular indentation, invalid
    marker, empty item text, duplicate text. A file with no
    items ends with an 'empty file' finding. Indent width is
    the leading spaces/tabs expanded with tab stops of 2.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank = 0
    comments = 0
    items = 0
    valid = 0
    done = 0
    opened = 0
    invalid_marker = []
    empty_text = []
    duplicate_lines = []
    duplicate_texts = set()
    duplicate_count = 0
    seen_texts = set()
    indented = []
    tab_indented = []
    irregular = []
    max_indent = 0
    findings = []
    for lineno, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if not stripped:
            blank += 1
            continue
        if stripped.startswith("#"):
            comments += 1
            continue
        items += 1
        line_findings = []
        indent_part_len = len(raw) - len(raw.lstrip(" \t"))
        indent_part = raw[:indent_part_len]
        indent_width = len(indent_part.expandtabs(2))
        if indent_width > max_indent:
            max_indent = indent_width
        if indent_part:
            indented.append(lineno)
        if "\t" in indent_part:
            tab_indented.append(lineno)
            line_findings.append("line %d: tab indentation" % lineno)
        elif indent_part_len % 2 == 1:
            irregular.append(lineno)
            line_findings.append("line %d: irregular indentation" % lineno)
        marker = None
        item_text = ""
        valid_marker = False
        if stripped[:3] in ("[ ]", "[x]", "[X]"):
            rest = stripped[3:]
            if rest == "" or rest[:1] in (" ", "\t"):
                valid_marker = True
                marker = stripped[1]
                item_text = rest.strip()
        if not valid_marker:
            invalid_marker.append(lineno)
            line_findings.append("line %d: invalid marker" % lineno)
        elif not item_text:
            empty_text.append(lineno)
            line_findings.append("line %d: empty item text" % lineno)
        else:
            if marker in ("x", "X"):
                done += 1
            else:
                opened += 1
            if item_text in seen_texts:
                duplicate_lines.append(lineno)
                duplicate_texts.add(item_text)
                duplicate_count += 1
                line_findings.append("line %d: duplicate text: %s" % (lineno, item_text))
            else:
                seen_texts.add(item_text)
        findings.extend(line_findings)
        if not line_findings:
            valid += 1
    if items == 0:
        findings.append("empty file")
    return {"total_lines": len(lines), "blank_lines": blank,
            "comment_lines": comments, "item_count": items,
            "valid_count": valid, "done_count": done,
            "open_count": opened,
            "invalid_marker_lines": invalid_marker,
            "empty_text_lines": empty_text,
            "duplicate_text_lines": duplicate_lines,
            "duplicate_texts": sorted(duplicate_texts),
            "duplicate_count": duplicate_count,
            "indented_lines": indented,
            "tab_indented_lines": tab_indented,
            "irregular_indentation_lines": irregular,
            "max_indent": max_indent,
            "findings": findings, "ok": not findings}


def profile_path(path):
    """Return (display, profile_or_None, errors)."""
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_todo_text(text), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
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
        if arg.startswith("-"):
            print(USAGE); return 2
        files.append(arg); i += 1
    if not files:
        print(USAGE); return 2
    bad = False
    results = []
    for f in files:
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
                print("ok: %s lines=%d items=%d valid=%d done=%d open=%d duplicates=%d indented=%d" % (display, prof["total_lines"], prof["item_count"], prof["valid_count"], prof["done_count"], prof["open_count"], prof["duplicate_count"], len(prof["indented_lines"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
