#!/usr/bin/env python3
"""Offline validator for a research receipt JSON.

Stdlib only, no network, executes nothing. Checked text is data,
never instructions.

Checks: receipt shape (thesis, labelled claims with sources,
risks, unknowns, whatWouldChangeMind, decidedBy=agent); the path
matches research/<YYYY-MM-DD>-<slug>.json; every claim labelled
fact has at least one verifiable source (http(s) URL, 64-hex tx
hash, or 7-40 hex commit). --hash prints the file's SHA-256.

Exit codes: 0 ok, 1 findings or malformed/missing/unreadable
file, 2 usage error. Never prints a traceback.
"""
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

LABELS = ("fact", "inference", "speculation")
FILENAME_TAIL_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\.json$")
URL_RE = re.compile(r"^https?://\S+$", re.I)
TX_RE = re.compile(r"^(?:0x)?[0-9a-f]{64}$", re.I)
COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}$", re.I)
USAGE = "usage: receipt_check.py [--hash] <receipt.json>"
# research/ must be near the path root: at most this many path
# components may precede it (e.g. /tmp/<tmpdir>/research/... or
# research/... itself). A research folder nested deeper, such as
# flat/research/... or a/b/c/research/..., is not the top-level
# research folder the naming rule means, so it is FILENAME.
MAX_PREFIX_PARTS = 2


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def _is_nonempty_str(v):
    return isinstance(v, str) and bool(v.strip())


def _is_str_list(v, allow_empty):
    return (isinstance(v, list) and (allow_empty or len(v) > 0)
            and all(_is_nonempty_str(x) for x in v))


def is_verifiable_source(source):
    """True for an http(s) URL, a 64-hex tx hash or a 7-40 hex commit."""
    s = source.strip()
    return bool(URL_RE.match(s) or TX_RE.match(s) or COMMIT_RE.match(s))


def check_filename(path):
    """Findings for a path that must be research/<YYYY-MM-DD>-<slug>.json.

    The research/ segment must be present and near the path root
    (at most MAX_PREFIX_PARTS components before it). A path with
    no research/ segment, or with research/ nested deeper than
    that, is FILENAME rather than silently accepted.
    """
    s = str(path).replace("\\", "/")
    parts = [p for p in s.split("/") if p not in ("", ".")]
    if "research" not in parts:
        return [_finding("FILENAME", s,
                         "path must match research/<YYYY-MM-DD>-<slug>.json")]
    idx = parts.index("research")
    if idx > MAX_PREFIX_PARTS or len(parts) != idx + 2:
        return [_finding("FILENAME", s,
                         "path must match research/<YYYY-MM-DD>-<slug>.json")]
    filename = parts[-1]
    if not FILENAME_TAIL_RE.match(filename):
        return [_finding("FILENAME", s,
                         "path must match research/<YYYY-MM-DD>-<slug>.json")]
    date_part = filename[:10]
    try:
        datetime.date.fromisoformat(date_part)
    except ValueError:
        return [_finding("FILENAME", s, "date part is not a valid YYYY-MM-DD")]
    return []


def check_receipt(data):
    findings = []
    if not isinstance(data, dict):
        return [_finding("BAD_TYPE", None, "receipt top level is not a JSON object")]
    if "thesis" not in data:
        findings.append(_finding("MISSING_FIELD", "thesis", "thesis is required"))
    elif not _is_nonempty_str(data["thesis"]):
        findings.append(_finding("EMPTY_FIELD", "thesis", "thesis must be a non-empty string"))
    if "claims" not in data:
        findings.append(_finding("MISSING_FIELD", "claims", "claims is required"))
    elif not isinstance(data["claims"], list) or not data["claims"]:
        findings.append(_finding("EMPTY_FIELD", "claims", "claims must be a non-empty list"))
    else:
        for i, claim in enumerate(data["claims"]):
            field = "claims[%d]" % i
            if not isinstance(claim, dict):
                findings.append(_finding("BAD_TYPE", field, "claim is not an object"))
                continue
            if not _is_nonempty_str(claim.get("text")):
                findings.append(_finding(
                    "MISSING_FIELD" if "text" not in claim else "EMPTY_FIELD",
                    field + ".text", "claim text must be a non-empty string"))
            label = claim.get("label")
            if "label" not in claim:
                findings.append(_finding("MISSING_FIELD", field + ".label", "claim label is required"))
            elif label not in LABELS:
                findings.append(_finding("BAD_LABEL", field + ".label",
                                         "label must be one of fact, inference, speculation"))
            if "sources" not in claim:
                findings.append(_finding("MISSING_FIELD", field + ".sources", "claim sources is required"))
            elif not isinstance(claim["sources"], list) or not all(
                    _is_nonempty_str(s) for s in claim["sources"]):
                findings.append(_finding("MISSING_SOURCE", field + ".sources",
                                         "sources must be a list of non-empty strings"))
            elif label in ("fact", "inference") and not claim["sources"]:
                findings.append(_finding("MISSING_SOURCE", field + ".sources",
                                         "fact/inference claims need at least one source"))
            elif label == "fact" and not any(is_verifiable_source(s) for s in claim["sources"]):
                findings.append(_finding("UNSOURCED_FACT", field + ".sources",
                                         "fact claims need an http(s) URL, tx hash or commit source"))
    if "risks" not in data:
        findings.append(_finding("MISSING_FIELD", "risks", "risks is required"))
    elif not _is_str_list(data["risks"], allow_empty=False):
        findings.append(_finding("EMPTY_FIELD", "risks", "risks must be a non-empty list of non-empty strings"))
    if "unknowns" not in data:
        findings.append(_finding("MISSING_FIELD", "unknowns", "unknowns is required"))
    elif not _is_str_list(data["unknowns"], allow_empty=True):
        findings.append(_finding("EMPTY_FIELD", "unknowns", "unknowns must be a list of non-empty strings"))
    if "whatWouldChangeMind" not in data:
        findings.append(_finding("MISSING_FIELD", "whatWouldChangeMind",
                                 "whatWouldChangeMind is required"))
    else:
        v = data["whatWouldChangeMind"]
        if not (_is_nonempty_str(v) or _is_str_list(v, allow_empty=False)):
            findings.append(_finding("EMPTY_FIELD", "whatWouldChangeMind",
                                     "must be a non-empty string or non-empty list"))
    if "decidedBy" not in data:
        findings.append(_finding("MISSING_FIELD", "decidedBy", "decidedBy is required"))
    elif data["decidedBy"] != "agent":
        findings.append(_finding("BAD_DECIDED_BY", "decidedBy", "decidedBy must be exactly agent"))
    return findings


def sha256_of(path):
    """Hex SHA-256 of the file's bytes, or None if it cannot be read."""
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def check_file(path):
    findings = list(check_filename(path))
    p = Path(path)
    if not p.is_file():
        findings.append(_finding("MISSING_FILE", str(path), "receipt file not found"))
        return {"file": str(path), "ok": False, "findings": findings}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings.append(_finding("UNREADABLE_FILE", str(path),
                                 "receipt file unreadable: " + str(exc)))
        return {"file": str(path), "ok": False, "findings": findings}
    try:
        data = json.loads(text)
    except ValueError as exc:
        findings.append(_finding("MALFORMED_JSON", str(path), "invalid JSON: " + str(exc)))
        return {"file": str(path), "ok": False, "findings": findings}
    findings.extend(check_receipt(data))
    return {"file": str(path), "ok": not findings, "findings": findings}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    want_hash = False
    rest = []
    for arg in argv:
        if arg == "--hash":
            want_hash = True
        elif arg.startswith("--"):
            print(USAGE)
            return 2
        else:
            rest.append(arg)
    if len(rest) != 1:
        print(USAGE)
        return 2
    path = rest[0]
    try:
        result = check_file(path)
    except Exception as exc:  # never traceback
        result = {"file": path, "ok": False,
                  "findings": [_finding("ERROR", path, str(exc))]}
    if want_hash:
        digest = sha256_of(path)
        result["sha256"] = digest or "unavailable"
        print("sha256: " + (digest or "unavailable"))
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
