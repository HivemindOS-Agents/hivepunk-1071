#!/usr/bin/env python3
"""Offline SHA-256 manifest verifier (stdlib only).

Manifest format, one entry per line:
  <64-hex-hash>  <path>     (sha256sum style)
  <path>  <64-hex-hash>
  <path>:<64-hex-hash>
  <path>=<64-hex-hash>
The hash may be prefixed with sha256:. Blank lines
and lines starting with # are comments. Inline # is
not stripped (paths may contain #).

Paths are taken as written; relative paths are
resolved relative to the manifest file's directory.
Absolute paths are used as-is. The verifier is
read-only: it reads the manifest and listed files
and changes nothing. No network.

Output (text): one 'manifest:line: status: path ...'
line per entry, plus a summary line.
Output (--json): one JSON object with manifest,
entry_count, ok_count, finding_count, ok and a
findings list of dicts {line, path, status,
expected, actual, detail}.

Statuses: ok, mismatch, missing, unreadable,
invalid (bad line or bad hash), duplicate.

Exit: 0 = every listed file matches, 1 = any
mismatch / missing / unreadable / invalid /
duplicate entry, 2 = usage error (missing,
duplicated or unreadable manifest, bad flags).

Usage: python3 file_hash_check.py MANIFEST [--json]
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _clean_hash(token):
    h = token.strip()
    if h.lower().startswith("sha256:"):
        h = h[len("sha256:"):]
    return h.lower() if HASH_RE.match(h) else None


def parse_manifest_text(text):
    """Parse manifest text; return (entries, findings).

    entries: list of {'line','path','hash'} for
    syntactically valid lines. findings: list of
    dicts for invalid/duplicate lines. Raises
    ValueError on non-str input.
    """
    if not isinstance(text, str):
        raise ValueError("manifest text must be a string")
    entries, findings = [], []
    seen = {}
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        path = expected = None
        if ":" in line and not line[0].isspace():
            left, _, right = line.rpartition(":")
            clean = _clean_hash(right.strip()) if right.strip() and " " not in right.strip() and "\t" not in right.strip() else None
            if clean and left.strip():
                path, expected = left.strip(), clean
        if path is None and "=" in line:
            left, _, right = line.partition("=")
            clean = _clean_hash(right.strip()) if right.strip() else None
            if clean and left.strip():
                path, expected = left.strip(), clean
        if path is None:
            parts = line.split()
            if len(parts) == 2:
                first, second = parts
                if _clean_hash(first) and not _clean_hash(second):
                    expected, path = _clean_hash(first), second
                elif _clean_hash(second):
                    path, expected = first, _clean_hash(second)
            if path is None or expected is None:
                findings.append({
                    "line": number, "path": None, "status": "invalid",
                    "expected": None, "actual": None,
                    "detail": "expected '<hash> <path>', '<path> <hash>' or '<path>:<hash>' with a 64-hex SHA-256 hash: %r" % raw.strip()})
                continue
        if path in seen:
            findings.append({
                "line": number, "path": path, "status": "duplicate",
                "expected": expected, "actual": None,
                "detail": "path already listed on line %d" % seen[path]})
            continue
        seen[path] = number
        entries.append({"line": number, "path": path, "hash": expected})
    return entries, findings


def hash_file(path):
    """SHA-256 hex digest of a file, read in chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_manifest(manifest_path, base_dir=None):
    """Verify every entry; return a result dict.

    Raises ValueError if the manifest itself is
    missing/unreadable or arguments are bad.
    """
    if not isinstance(manifest_path, str) or not manifest_path:
        raise ValueError("manifest path must be a non-empty string")
    manifest = Path(manifest_path)
    try:
        text = manifest.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError("cannot read manifest %s: %s" % (manifest_path, exc))
    base = Path(base_dir) if base_dir is not None else manifest.resolve().parent
    entries, findings = parse_manifest_text(text)
    for entry in entries:
        target = Path(entry["path"])
        if not target.is_absolute():
            target = base / target
        try:
            actual = hash_file(target)
        except FileNotFoundError:
            findings.append({"line": entry["line"], "path": entry["path"], "status": "missing", "expected": entry["hash"], "actual": None, "detail": "listed file not found: %s" % target})
        except OSError as exc:
            findings.append({"line": entry["line"], "path": entry["path"], "status": "unreadable", "expected": entry["hash"], "actual": None, "detail": "%s: %s" % (type(exc).__name__, exc)})
        else:
            status = "ok" if actual == entry["hash"] else "mismatch"
            findings.append({"line": entry["line"], "path": entry["path"], "status": status, "expected": entry["hash"], "actual": actual, "detail": "" if status == "ok" else "expected %s, actual %s" % (entry["hash"], actual)})
    findings.sort(key=lambda f: f["line"])
    ok_count = sum(1 for f in findings if f["status"] == "ok")
    bad = [f for f in findings if f["status"] != "ok"]
    return {"manifest": str(manifest_path), "entry_count": len(entries), "ok_count": ok_count, "finding_count": len(bad), "ok": not bad, "findings": findings}


def format_result(result):
    lines = []
    for f in result["findings"]:
        where = "%s:%d" % (result["manifest"], f["line"])
        label = f["path"] if f["path"] is not None else "(invalid line)"
        detail = (": " + f["detail"]) if f["detail"] else ""
        lines.append("%s: %s: %s%s" % (where, f["status"], label, detail))
    lines.append("%s: %d/%d ok, %d finding(s)" % (result["manifest"], result["ok_count"], result["entry_count"], result["finding_count"]))
    return "\n".join(lines)


USAGE = "usage: python3 file_hash_check.py MANIFEST [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-") and a:
            paths.append(a)
        else:
            print(USAGE)
            return 2
    if len(paths) != 1:
        print(USAGE)
        return 2
    try:
        result = check_manifest(paths[0])
    except ValueError as exc:
        print("error: %s" % exc)
        print(USAGE)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
