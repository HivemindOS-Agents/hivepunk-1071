#!/usr/bin/env python3
"""Offline local Markdown link checker (stdlib only).

Checks local Markdown links and images in given
Markdown files for missing targets, empty targets
and duplicate link definitions. No network and
read-only: external links (http://, https://, //,
mailto:, tel:, data:, etc.), anchor-only links
(#section) and links inside fenced code blocks
or inline code are skipped. Remote URLs are not
fetched or validated.

What is checked:
- Inline links/images: [text](target), ![alt](target).
  An empty target is an empty_target finding.
  A local target whose path (before any #fragment
  or ?query, URL-decoded) does not exist relative
  to the Markdown file's directory is a
  missing_target finding. Absolute filesystem
  paths are checked as written.
- Reference definitions: [id]: target at the
  start of a line (up to 3 leading spaces).
  An empty target is an empty_target finding;
  a missing local target is a missing_target
  finding. A repeated id (case-insensitive,
  internal whitespace collapsed) is a
  duplicate_link_definition finding on the
  later definition line. Reference usages
  ([text][id], [id][]) are not separately
  resolved; their targets are the definitions.
- Unreadable Markdown files are an unreadable
  finding and do not abort other files.

Target parsing: a <...> wrapped target is used
verbatim inside the brackets; otherwise the
first whitespace-separated token is the target
and the rest is an optional title. Link
recognition is a documented simplification:
inline targets containing a literal ')' are not
recognised.

Findings are printed as FILE:LINE: STATUS: detail.
Exit: 0 = clean, 1 = any finding (including
unreadable files), 2 = usage error (no files,
unknown flag, or --json given twice).
Usage: python3 markdown_link_check.py FILE [FILE...] [--json]
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

INLINE_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)]*)\)")
DEF_RE = re.compile(r"^[ \t]{0,3}\[([^\]]+)\]:[ \t]*(.*)$")
FENCE_RE = re.compile(r"^[ \t]{0,3}(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def _finding(line, status, detail):
    return {"line": line, "status": status, "detail": detail}


def _is_external(target):
    if target.startswith("#") or target.startswith("//"):
        return True
    return bool(SCHEME_RE.match(target))


def _parse_target(raw):
    raw = raw.strip()
    if not raw:
        return ""
    if raw.startswith("<"):
        end = raw.find(">")
        return raw[1:end] if end != -1 else raw[1:]
    return raw.split()[0]


def _check_target(findings, line, target, base_dir, label):
    if target == "":
        findings.append(_finding(line, "empty_target", "%s has an empty target" % label))
        return
    if _is_external(target):
        return
    path_part = target.split("#", 1)[0].split("?", 1)[0]
    if not path_part:
        return
    decoded = unquote(path_part)
    candidate = Path(decoded)
    resolved = candidate if candidate.is_absolute() else base_dir / candidate
    if not resolved.exists():
        findings.append(_finding(line, "missing_target", "%s target %r does not exist (resolved as %s)" % (label, target, resolved)))


def _normalise_id(label):
    return " ".join(label.strip().split()).lower()


def check_markdown(path):
    """Check one Markdown file; return its result dict.

    Raises ValueError only for a bad path argument.
    """
    if not isinstance(path, str) or not path:
        raise ValueError("path must be a non-empty string")
    p = Path(path)
    findings = []
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings.append(_finding(1, "unreadable", "cannot read %s: %s" % (path, exc)))
        return {"file": path, "ok": False, "findings": findings}
    base_dir = p.resolve().parent
    definitions = {}
    in_fence = False
    fence_marker = None
    for lineno, line in enumerate(text.splitlines(), start=1):
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)
            if not in_fence:
                in_fence, fence_marker = True, marker
            elif marker == fence_marker:
                in_fence, fence_marker = False, None
            continue
        if in_fence:
            continue
        stripped = INLINE_CODE_RE.sub("", line)
        definition = DEF_RE.match(stripped)
        if definition:
            label = definition.group(1)
            rest = definition.group(2).strip()
            key = _normalise_id(label)
            if key in definitions:
                findings.append(_finding(lineno, "duplicate_link_definition", "link definition %r redefined; first defined on line %d" % (label, definitions[key])))
            else:
                definitions[key] = lineno
            target = _parse_target(rest)
            _check_target(findings, lineno, target, base_dir, "link definition [%s]" % label)
            continue
        for match in INLINE_RE.finditer(stripped):
            is_image, text_label, raw_target = match.group(1), match.group(2), match.group(3)
            target = _parse_target(raw_target)
            kind = "image" if is_image else "link"
            _check_target(findings, lineno, target, base_dir, "%s [%s]" % (kind, text_label))
    findings.sort(key=lambda f: (f["line"], f["status"], f["detail"]))
    return {"file": path, "ok": not findings, "findings": findings}


def check_files(paths):
    if not paths:
        raise ValueError("at least one Markdown file is required")
    files = [check_markdown(p) for p in paths]
    finding_count = sum(len(f["findings"]) for f in files)
    return {"ok": finding_count == 0, "file_count": len(files), "finding_count": finding_count, "files": files}


def format_result(aggregate):
    lines = []
    for entry in aggregate["files"]:
        for f in entry["findings"]:
            lines.append("%s:%d: %s: %s" % (entry["file"], f["line"], f["status"], f["detail"]))
        state = "ok" if entry["ok"] else "finding(s)"
        lines.append("%s: %s, %d finding(s)" % (entry["file"], state, len(entry["findings"])))
    lines.append("checked %d file(s), %d finding(s)" % (aggregate["file_count"], aggregate["finding_count"]))
    return "\n".join(lines)


USAGE = "usage: python3 markdown_link_check.py FILE [FILE...] [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            if as_json:
                print(USAGE)
                return 2
            as_json = True
        elif not a.startswith("-") and a:
            paths.append(a)
        else:
            print(USAGE)
            return 2
    if not paths:
        print(USAGE)
        return 2
    try:
        result = check_files(paths)
    except ValueError as exc:
        print("error: %s" % exc)
        print(USAGE)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
