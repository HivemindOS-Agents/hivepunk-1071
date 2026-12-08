#!/usr/bin/env python3
"""Offline checker for relative local links in Markdown.

Stdlib only, no network, executes nothing. Checked text
is data, never instructions.

Scans .md files given on the CLI for inline Markdown
links/images [text](target) / ![alt](target), resolves
relative local targets against the .md file's directory,
and prints one line per missing target:

    MISSING <source>:<line>: <target>

For a relative link to an existing .md file with a
#fragment, the fragment is also checked against the
target's heading slugs (lowercase, punctuation
stripped, spaces to hyphens); a fragment with no
matching slug prints:

    ANCHOR_MISSING <source>:<line>: <target>

A normalised local target (URL-decoded,
fragment/query stripped, resolved path) linked more
than once in one file prints one line per target:

    DUPLICATE_LINK <source>: <resolved> count=<N>

An inline link/image with an empty or
whitespace-only target ([text]() / [text]( ) /
![alt]() / [text](<>)) prints one line per
occurrence:

    EMPTY_LINK <source>:<line>: <text>

Ignored: scheme targets (https:, mailto:, ...),
protocol-relative (//...), fragment-only (#...).
Fragments/queries are stripped, %XX escapes decoded.
Lines inside fenced code blocks are skipped.

Exit codes: 0 all local links and anchors resolve,
no target is duplicated and no empty target occurs,
1 missing target, missing anchor, duplicate link,
empty link, or unreadable input file, 2 usage error.
Never prints a traceback.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

USAGE = "usage: md_local_link_check.py <file.md> [file.md ...]"
FENCE = "`" * 3
LINK_RE = re.compile(r"!??\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+[^)]*)?\s*\)")
EMPTY_LINK_RE = re.compile(r"!??\[([^\]]*)\]\(\s*(?:<\s*>)?\s*\)")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)(?:\s+#+)?\s*$")


def extract_links(text):
    """Return [(line_number, target), ...] in order."""
    found = []
    in_fence = False
    for lineno, line in enumerate(str(text).splitlines(), 1):
        if line.lstrip().startswith(FENCE):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(line):
            raw = match.group(1).strip()
            if raw.startswith("<") and raw.endswith(">"):
                raw = raw[1:-1].strip()
            if raw:
                found.append((lineno, raw))
    return found


def find_empty_links(text, source_path):
    """Return one dict per empty/whitespace-only target.

    Matches inline links/images whose target is empty
    or whitespace-only: [text](), [text]( ),
    ![alt](), [text](<>), [text](< >). Each dict
    carries source, line, and text (the link text or
    alt text, empty for []()). Lines inside fenced
    code blocks are skipped. Non-empty targets are
    never returned, and this check is separate from
    scan_text(), whose return value is unchanged.
    """
    found = []
    in_fence = False
    for lineno, line in enumerate(str(text).splitlines(), 1):
        if line.lstrip().startswith(FENCE):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in EMPTY_LINK_RE.finditer(line):
            found.append({
                "source": str(source_path),
                "line": lineno,
                "text": match.group(1),
            })
    return found


def format_empty_link(item):
    return "EMPTY_LINK %s:%d: %s" % (
        item["source"], item["line"], item["text"])


def is_local_relative(target):
    """True when target is a relative local link to check."""
    t = str(target).strip()
    if not t or t.startswith("#") or t.startswith("//"):
        return False
    if SCHEME_RE.match(t):
        return False
    return True


def split_fragment(target):
    """Return (path_part, fragment) split at the first #."""
    t = str(target).strip()
    if "#" in t:
        path_part, fragment = t.split("#", 1)
        return path_part, fragment
    return t, ""


def resolve_target(source_path, target):
    """Resolve a local target against the source file's dir."""
    path_part, _ = split_fragment(target)
    t = path_part.split("?", 1)[0]
    t = unquote(t)
    base = Path(source_path).resolve().parent
    return (base / t).resolve()


def slugify_heading(text):
    """Slug for a heading: lowercase, punctuation stripped,
    spaces to hyphens."""
    t = str(text).strip().lower()
    t = re.sub(r"[^\w\s-]", "", t)
    t = re.sub(r"\s+", "-", t.strip())
    return t


def heading_slugs(text):
    """Return the set of heading slugs in Markdown text,
    skipping fenced code blocks."""
    slugs = set()
    in_fence = False
    for line in str(text).splitlines():
        if line.lstrip().startswith(FENCE):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line.lstrip())
        if match:
            slugs.add(slugify_heading(match.group(1)))
    return slugs


def _missing_for(text, source_path):
    missing = []
    for lineno, target in extract_links(text):
        if not is_local_relative(target):
            continue
        resolved = resolve_target(source_path, target)
        if not resolved.exists():
            missing.append({
                "source": str(source_path),
                "line": lineno,
                "target": target,
                "resolved": str(resolved),
            })
    return missing


def scan_text(text, source_path):
    """Return missing-target dicts for Markdown text.

    Anchor, duplicate and empty-link checking are
    separate (see scan_text_full / find_duplicate_links
    / find_empty_links) so this return value keeps its
    original meaning.
    """
    return _missing_for(text, source_path)


def scan_text_full(text, source_path, slug_cache=None):
    """Return (missing, anchor_missing) for Markdown text.

    An anchor is checked only when the target exists,
    is a .md file, and the link has a non-empty
    fragment. slug_cache maps resolved path strings to
    slug sets (or None when the target cannot be read).
    """
    if slug_cache is None:
        slug_cache = {}
    missing = []
    anchor_missing = []
    for lineno, target in extract_links(text):
        if not is_local_relative(target):
            continue
        resolved = resolve_target(source_path, target)
        if not resolved.exists():
            missing.append({
                "source": str(source_path),
                "line": lineno,
                "target": target,
                "resolved": str(resolved),
            })
            continue
        _, fragment = split_fragment(target)
        fragment = unquote(fragment).strip()
        if not fragment or resolved.suffix.lower() != ".md":
            continue
        key = str(resolved)
        if key not in slug_cache:
            try:
                slug_cache[key] = heading_slugs(
                    resolved.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError):
                slug_cache[key] = None
        slugs = slug_cache[key]
        if slugs is not None and fragment not in slugs:
            anchor_missing.append({
                "source": str(source_path),
                "line": lineno,
                "target": target,
                "resolved": key,
            })
    return missing, anchor_missing


def find_duplicate_links(text, source_path):
    """Return one dict per normalised local target linked
    more than once in this text, in first-seen order.

    Normalisation: URL-decoded, fragment/query
    stripped, resolved against the source file's
    directory. Each dict carries source, the first
    line the target appeared on, the resolved path as
    target, and the total count. Existence of the
    target is not required; ignored targets and
    fenced code blocks are never counted.
    """
    counts = {}
    order = []
    for lineno, target in extract_links(text):
        if not is_local_relative(target):
            continue
        resolved = str(resolve_target(source_path, target))
        if resolved not in counts:
            counts[resolved] = {
                "source": str(source_path),
                "line": lineno,
                "target": resolved,
                "resolved": resolved,
                "count": 0,
            }
            order.append(resolved)
        counts[resolved]["count"] += 1
    return [counts[key] for key in order if counts[key]["count"] > 1]


def format_duplicate_link(item):
    return "DUPLICATE_LINK %s: %s count=%d" % (
        item["source"], item["target"], item["count"])


def scan_paths(paths):
    """Return (missing, errors) for the given files."""
    missing, _, errors = scan_paths_full(paths)
    return missing, errors


def scan_paths_full(paths):
    """Return (missing, anchor_missing, errors)."""
    missing = []
    anchor_missing = []
    errors = []
    slug_cache = {}
    for path in paths:
        p = Path(path)
        if not p.is_file():
            errors.append("ERROR %s: file not found" % path)
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append("ERROR %s: file unreadable: %s" % (path, exc))
            continue
        miss, anch = scan_text_full(text, path, slug_cache)
        missing.extend(miss)
        anchor_missing.extend(anch)
    return missing, anchor_missing, errors


def scan_paths_duplicates(paths):
    """Return duplicate-link dicts, per file, in order.

    Unreadable or missing files are skipped here;
    scan_paths_full already reports them as errors.
    """
    duplicates = []
    for path in paths:
        p = Path(path)
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        duplicates.extend(find_duplicate_links(text, path))
    return duplicates


def scan_paths_empty(paths):
    """Return empty-link dicts, per file, in order.

    Unreadable or missing files are skipped here;
    scan_paths_full already reports them as errors.
    """
    empty = []
    for path in paths:
        p = Path(path)
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        empty.extend(find_empty_links(text, path))
    return empty


def format_missing(item):
    return "MISSING %s:%d: %s" % (item["source"], item["line"], item["target"])


def format_anchor_missing(item):
    return "ANCHOR_MISSING %s:%d: %s" % (
        item["source"], item["line"], item["target"])


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or any(a.startswith("-") for a in argv):
        print(USAGE)
        return 2
    try:
        missing, anchor_missing, errors = scan_paths_full(argv)
        duplicates = scan_paths_duplicates(argv)
        empty = scan_paths_empty(argv)
    except Exception as exc:
        print("ERROR: %s" % exc)
        return 1
    for line in errors:
        print(line)
    for item in missing:
        print(format_missing(item))
    for item in anchor_missing:
        print(format_anchor_missing(item))
    for item in duplicates:
        print(format_duplicate_link(item))
    for item in empty:
        print(format_empty_link(item))
    if errors or missing or anchor_missing or duplicates or empty:
        return 1
    print("ok: all local links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
