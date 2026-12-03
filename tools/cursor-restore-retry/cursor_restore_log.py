#!/usr/bin/env python3
"""Offline parser for a saved login/startup log.

Looks for cursor-restore attempts, counts bounded
retries, and reports whether restore completed.
Every finding is printed as file:line evidence.

Documented patterns (case-insensitive):
  attempt : a cursor-restore / restore-cursor phrase
            together with attempt|retry|try|start|
            started|begin|began|initiat*|restoring,
            or restoring together with cursor.
  retry   : an attempt line containing retry|retries|
            retrying. Only explicit retry words count;
            attempt-number lines are attempts, not
            retries, unless they also say retry.
  completed: a cursor-restore / restoration phrase
            together with complet*|succeeded|success*|
            finished|done|restored, or restored
            together with cursor (either order).
            Lines saying "not completed" or "failed"
            are never counted as completed.
  failure : an attempt line containing fail|error.

Retrying is bounded when retry_count <= max_retries
(default 3, override with --max-retries N). The
bound is reported separately; it does not change
the exit code, which depends only on completion.

Stdlib only, no network, read-only. Exit: 0 restore
completed, 1 not completed or unreadable file,
2 usage error.

Usage: python3 cursor_restore_log.py PATH [--max-retries N] [--json]
"""
import json
import re
import sys
from pathlib import Path

DEFAULT_MAX_RETRIES = 3

_PHRASE = r"(?:cursor[-_ ]?restore|restore[-_ ]?cursor)"
_ATTEMPT_WORD = r"(?:attempt|retry|try|start|started|begin|began|initiat\w*|restoring)"
ATTEMPT_RE = re.compile(
    r"%s.*\b%s\b|\b(?:attempt|retry)\b.*%s|\brestoring\b.*\bcursor\b|\bcursor\b.*\brestoring\b"
    % (_PHRASE, _ATTEMPT_WORD, _PHRASE), re.IGNORECASE)
RETRY_RE = re.compile(r"\b(?:retry|retries|retrying)\b", re.IGNORECASE)
SUCCESS_RE = re.compile(
    r"(?:%s|restoration).*\b(?:complet\w*|succeeded|success\w*|finished|done|restored)\b|\brestored\b.*\bcursor\b|\bcursor\b.*\brestored\b"
    % _PHRASE, re.IGNORECASE)
FAIL_RE = re.compile(r"\b(?:fail\w*|error)\b", re.IGNORECASE)
NEGATIVE_RE = re.compile(r"\bnot complet|\bfailed\b", re.IGNORECASE)


def _validate_max_retries(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("max retries must be an integer")
    if value < 0:
        raise ValueError("max retries must be at least 0")
    return value


def parse_text(text, max_retries=DEFAULT_MAX_RETRIES):
    """Parse log text; return counts, verdict and evidence.

    Each evidence item is {'line','kind','text'} where
    kind is attempt|retry|success|failure. A line may
    appear under more than one kind (e.g. retry and
    failure). Raises ValueError on non-text input or
    bad max_retries.
    """
    if not isinstance(text, str):
        raise ValueError("text input must be a string")
    max_retries = _validate_max_retries(max_retries)
    attempts, retries, successes, failures = [], [], [], []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        is_attempt = bool(ATTEMPT_RE.search(line))
        if is_attempt:
            attempts.append({"line": number, "kind": "attempt", "text": line})
            if RETRY_RE.search(line):
                retries.append({"line": number, "kind": "retry", "text": line})
            if FAIL_RE.search(line):
                failures.append({"line": number, "kind": "failure", "text": line})
        if SUCCESS_RE.search(line) and not NEGATIVE_RE.search(line):
            successes.append({"line": number, "kind": "success", "text": line})
    evidence = attempts + retries + successes + failures
    evidence.sort(key=lambda e: (e["line"], e["kind"]))
    completed = len(successes) > 0
    return {
        "max_retries": max_retries,
        "attempt_count": len(attempts),
        "retry_count": len(retries),
        "within_bound": len(retries) <= max_retries,
        "completed": completed,
        "attempts": attempts,
        "retries": retries,
        "successes": successes,
        "failures": failures,
        "evidence": evidence,
        "evidence_count": len(evidence),
    }


def parse_file(path, max_retries=DEFAULT_MAX_RETRIES):
    """Parse one log file; adds 'file' and 'error'."""
    max_retries = _validate_max_retries(max_retries)
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        result = {"file": str(path),
                  "error": "%s: %s" % (type(exc).__name__, exc)}
        result.update(parse_text("", max_retries))
        result["completed"] = False
        return result
    result = parse_text(text, max_retries)
    result["file"] = str(path)
    result["error"] = None
    return result


def format_result(result):
    """One 'file:line: kind: text' line per evidence item."""
    if result.get("error"):
        return "%s: error: %s" % (result["file"], result["error"])
    if not result["evidence"]:
        return "%s: no cursor-restore evidence; completed: %s; retries: %d/%d" % (
            result["file"], str(result["completed"]).lower(),
            result["retry_count"], result["max_retries"])
    lines = ["%s:%d: %s: %s" % (result["file"], e["line"], e["kind"], e["text"])
             for e in result["evidence"]]
    lines.append("%s: completed: %s; attempts: %d; retries: %d/%d (within_bound: %s)" % (
        result["file"], str(result["completed"]).lower(),
        result["attempt_count"], result["retry_count"],
        result["max_retries"], str(result["within_bound"]).lower()))
    return "\n".join(lines)


USAGE = "usage: python3 cursor_restore_log.py PATH [--max-retries N] [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    max_retries = DEFAULT_MAX_RETRIES
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            as_json = True
        elif a == "--max-retries":
            i += 1
            if i >= len(args):
                print(USAGE)
                return 2
            try:
                max_retries = _validate_max_retries(int(args[i]))
            except ValueError:
                print(USAGE)
                return 2
        elif a.startswith("--max-retries="):
            try:
                max_retries = _validate_max_retries(int(a[len("--max-retries="):]))
            except ValueError:
                print(USAGE)
                return 2
        elif not a.startswith("-"):
            paths.append(a)
        else:
            print(USAGE)
            return 2
        i += 1
    if len(paths) != 1:
        print(USAGE)
        return 2
    result = parse_file(paths[0], max_retries)
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["completed"] else 1


if __name__ == "__main__":
    sys.exit(main())
