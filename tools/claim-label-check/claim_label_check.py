#!/usr/bin/env python3
"""Offline checker for labelled factual claims in Markdown.

Scans a Markdown file for lines that look like factual claims
and flags claim lines that lack a FACT / DERIVED / UNKNOWN
label together with a source on the same line.

A claim line is considered labelled only when it contains:
  - a label token: FACT, DERIVED, or UNKNOWN (whole word), and
  - a source field: the word "source:" followed by non-empty text
    (e.g. "source: saved read 2026-12-03" or "[source: ...]").

Heuristic for a claim line (documented, not semantic truth):
a non-empty line outside a fenced code block, not a heading,
not a horizontal rule and not a table separator, whose text
after stripping a list/blockquote marker is sentence-like:
it contains a claim verb (is/are/was/were/has/have/had/can/
will/shows/means/equals/costs/takes/makes/contains/needs/
requires/reports/states) OR a digit or '%' OR a sentence
period '.' anywhere in the line (so a sentence ending in a
period before a trailing FACT/source label still counts).
Blank lines, headings, code fences and their contents,
horizontal rules, table separators, and fragments with none
of the above are not treated as claims.

Stdlib only, no network, read-only. Exit: 0 no unlabeled
claims, 1 unlabeled claims found (or unreadable/invalid
input handled as 1 only for unreadable file, see below),
2 usage error. Unreadable file exits 1 with an error line
so callers never mistake it for clean.

Usage: python3 claim_label_check.py PATH [--json]
"""
import json
import re
import sys
from pathlib import Path

LABELS = ("FACT", "DERIVED", "UNKNOWN")
LABEL_RE = re.compile(r"\b(?:FACT|DERIVED|UNKNOWN)\b")
SOURCE_RE = re.compile(r"\bsource:\s*\S", re.IGNORECASE)
VERB_RE = re.compile(
    r"\b(?:is|are|was|were|has|have|had|can|will|shows?|means?|"
    r"equals?|costs?|takes|makes?|contains?|needs?|requires?|"
    r"reports?|states?)\b", re.IGNORECASE)
DIGIT_RE = re.compile(r"[0-9%]")
MARKER_RE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+|>\s*)")


def _is_exempt(stripped):
    if not stripped:
        return True
    if stripped.startswith("#"):
        return True
    if re.fullmatch(r"[-=_*]{3,}", stripped):
        return True
    if re.fullmatch(r"[|:\- ]+", stripped) and "-" in stripped:
        return True
    return False


def _is_claim(text):
    if VERB_RE.search(text) or DIGIT_RE.search(text):
        return True
    if "." in text:
        return True
    return False


def scan_text(text):
    """Return {total_lines, claim_lines, labelled, unlabeled:[...]}."""
    if not isinstance(text, str):
        raise ValueError("markdown input must be text")
    lines = text.splitlines()
    unlabeled = []
    claim_lines = 0
    labelled = 0
    in_fence = False
    fence = ""
    for lineno, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if stripped.startswith("~~~") or stripped.startswith("```"):
            marker = stripped[:3]
            if not in_fence:
                in_fence, fence = True, marker
            elif marker == fence:
                in_fence, fence = False, ""
            continue
        if in_fence or _is_exempt(stripped):
            continue
        body = MARKER_RE.sub("", stripped)
        if not _is_claim(body):
            continue
        claim_lines += 1
        has_label = bool(LABEL_RE.search(raw))
        has_source = bool(SOURCE_RE.search(raw))
        if has_label and has_source:
            labelled += 1
        else:
            missing = []
            if not has_label:
                missing.append("label")
            if not has_source:
                missing.append("source")
            unlabeled.append({"line": lineno, "text": raw.strip(),
                              "missing": missing})
    return {"total_lines": len(lines), "claim_lines": claim_lines,
            "labelled": labelled, "unlabeled": unlabeled,
            "unlabeled_count": len(unlabeled)}


def scan_file(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return {"error": "%s: %s" % (type(exc).__name__, exc),
                "total_lines": 0, "claim_lines": 0, "labelled": 0,
                "unlabeled": [], "unlabeled_count": 0}
    result = scan_text(text)
    result["error"] = None
    return result


def format_result(result):
    if result.get("error"):
        return "error: %s" % result["error"]
    lines = ["claim_lines: %d" % result["claim_lines"],
             "labelled: %d" % result["labelled"],
             "unlabeled: %d" % result["unlabeled_count"]]
    for item in result["unlabeled"]:
        lines.append("line %d: missing %s: %s"
                     % (item["line"], ",".join(item["missing"]), item["text"]))
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    path, as_json = None, False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-") and path is None:
            path = a
        else:
            print("usage: python3 claim_label_check.py PATH [--json]")
            return 2
    if path is None:
        print("usage: python3 claim_label_check.py PATH [--json]")
        return 2
    result = scan_file(path)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json
          else format_result(result))
    if result.get("error"):
        return 1
    return 1 if result["unlabeled_count"] else 0


if __name__ == "__main__":
    sys.exit(main())
