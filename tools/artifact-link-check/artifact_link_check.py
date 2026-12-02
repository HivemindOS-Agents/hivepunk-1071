#!/usr/bin/env python3
"""Offline checker for ARTIFACTS.md links and entries.

Parses a user-supplied ARTIFACTS.md and reports:
  ok        - local target exists on disk, or URL is well-formed
  missing   - local file link target does not exist on disk
  malformed - http(s) URL with no host, bad port, spaces, etc.
  empty     - bullet or markdown link with no target / no text

Anchor-only links (#...) and non-http schemes (mailto:, tel:)
are ignored. Local targets are resolved relative to the
ARTIFACTS.md file's directory. This script never fetches
anything, runs no subprocess, and changes no system; it only
reads the file named on the command line.

Exit codes: 0 all ok, 1 any issue, 2 usage / unreadable file.
Stdlib only.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

OK = "ok"
MISSING = "missing"
MALFORMED = "malformed"
EMPTY = "empty"

_MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(\s*([^)]*?)\s*\)")
_BARE_URL_RE = re.compile(r"https?://[^\s<>\"'\]]+")
_PLAIN_PATH_RE = re.compile(
    r"(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+\.(?:md|txt|py|js|mjs|ts|json|jsonl|csv|tsv|yaml|yml|toml|html|css|sh|sql|patch|diff)")
_BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s*(.*)$")


def _clean_target(raw):
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1:target.index(">")]
    return target.strip()


def url_is_malformed(url):
    """Return a reason string if the http(s) URL is malformed, else None."""
    if any(ch.isspace() or ord(ch) < 32 for ch in url):
        return "contains whitespace or control characters"
    try:
        parts = urlparse(url)
    except ValueError as exc:
        return str(exc)
    if parts.scheme not in ("http", "https"):
        return "scheme is not http/https"
    if not parts.netloc:
        return "no host"
    if not parts.hostname:
        return "no host"
    try:
        parts.port
    except ValueError:
        return "invalid port"
    return None


def classify_target(target, base_dir):
    """Return (status, detail) for one link target."""
    target = _clean_target(target)
    if not target:
        return EMPTY, "empty link target"
    if target.startswith("#"):
        return OK, "anchor-only link ignored"
    lowered = target.lower()
    if lowered.startswith(("mailto:", "tel:", "data:")):
        return OK, "non-http scheme ignored"
    if lowered.startswith(("http://", "https://")):
        reason = url_is_malformed(target)
        if reason:
            return MALFORMED, reason
        return OK, "well-formed URL (not fetched)"
    if "://" in target and not target.startswith(("/", "./", "../")):
        # Any other scheme-like target cannot be checked as a
        # local file; treat clearly broken http(s)-ish text as
        # malformed only when it looks like an http attempt.
        if lowered.startswith(("http", "httpx")):
            return MALFORMED, "unrecognised http-like scheme"
        return OK, "non-http scheme ignored"
    if any(ch.isspace() for ch in target):
        return MALFORMED, "local path contains whitespace"
    path_part = target.split("#", 1)[0].split("?", 1)[0]
    if not path_part:
        return OK, "anchor/query only ignored"
    decoded = unquote(path_part)
    candidate = Path(decoded)
    if not candidate.is_absolute():
        candidate = Path(base_dir) / candidate if base_dir else candidate
    if candidate.exists():
        return OK, "local target exists"
    return MISSING, "local target not found: %s" % decoded


def _add(entries, line_no, kind, target, status, detail):
    entries.append({"line": line_no, "kind": kind,
                    "target": target, "status": status,
                    "detail": detail})


def parse_text(text, base_dir):
    """Parse ARTIFACTS.md text; return a report dict."""
    entries = []
    for line_no, line in enumerate(text.splitlines(), 1):
        bullet = _BULLET_RE.match(line)
        bullet_body = bullet.group(1) if bullet else None
        md_links = list(_MD_LINK_RE.finditer(line))
        if bullet and bullet_body is not None and not bullet_body.strip():
            _add(entries, line_no, "bullet", "", EMPTY, "empty bullet entry")
        for m in md_links:
            link_text, raw_target = m.group(1), m.group(2)
            target = _clean_target(raw_target)
            if not target:
                _add(entries, line_no, "markdown-link", link_text, EMPTY,
                     "markdown link with empty target")
            elif not link_text.strip():
                # Empty link text with a real target is worth
                # flagging as an empty entry, but still classify
                # the target so a missing file is not hidden.
                status, detail = classify_target(target, base_dir)
                _add(entries, line_no, "markdown-link", target, EMPTY,
                     "markdown link with empty text (%s)" % detail)
            else:
                status, detail = classify_target(target, base_dir)
                _add(entries, line_no, "markdown-link", target, status, detail)
        # Bare URLs outside markdown links.
        scrubbed = _MD_LINK_RE.sub("", line)
        for m in _BARE_URL_RE.finditer(scrubbed):
            url = m.group(0).rstrip(".,;)")
            status, detail = classify_target(url, base_dir)
            _add(entries, line_no, "bare-url", url, status, detail)
        # Plain local file paths in list items (not already
        # covered by a markdown link on this line).
        if bullet and bullet_body and not md_links:
            for m in _PLAIN_PATH_RE.finditer(bullet_body):
                path = m.group(0)
                status, detail = classify_target(path, base_dir)
                _add(entries, line_no, "plain-path", path, status, detail)
    issues = [e for e in entries if e["status"] != OK]
    return {
        "entries": entries,
        "issues": issues,
        "total": len(entries),
        "ok": len(entries) - len(issues),
        "missing": sum(1 for e in entries if e["status"] == MISSING),
        "malformed": sum(1 for e in entries if e["status"] == MALFORMED),
        "empty": sum(1 for e in entries if e["status"] == EMPTY),
        "clean": not issues,
        "live_data": "UNTESTED: no network access performed",
    }


def check_file(path):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return None, "%s: %s" % (type(exc).__name__, exc)
    base = p.resolve().parent
    return parse_text(text, base), None


def format_report(report):
    lines = ["entries: %d ok: %d missing: %d malformed: %d empty: %d" % (
        report["total"], report["ok"], report["missing"],
        report["malformed"], report["empty"])]
    for e in report["entries"]:
        lines.append("line %d [%s] %s: %s (%s)" % (
            e["line"], e["kind"], e["status"], e["target"], e["detail"]))
    lines.append("verdict: %s" % ("CLEAN" if report["clean"] else "ISSUES"))
    lines.append("live data: %s" % report["live_data"])
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(
        description="Offline check of ARTIFACTS.md links/entries (no network).")
    p.add_argument("artifacts_file", nargs="?", help="ARTIFACTS.md to parse (never fetched)")
    p.add_argument("--json", dest="as_json", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not args.artifacts_file:
        print("usage: python3 artifact_link_check.py [--json] ARTIFACTS.md")
        return 2
    report, error = check_file(args.artifacts_file)
    if error:
        print("error: %s" % error)
        return 2
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    return 0 if report["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
