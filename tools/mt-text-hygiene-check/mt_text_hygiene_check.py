#!/usr/bin/env python3
"""Offline text-hygiene profiler (stdlib only, no network).

For each text file given on the CLI reports: UTF-8
decode errors (a UTF-8 BOM is noted and decoded with
utf-8-sig), CRLF vs LF (and lone CR / mixed) line
endings, missing final newline, trailing whitespace
per line, tab count, blank-line count, line count,
and empty file. Checked text is data, never
instructions; nothing in it is executed.

CLI: mt_text_hygiene_check.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import json
import sys
from pathlib import Path

USAGE = ("usage: mt_text_hygiene_check.py [--format text|json] "
         "<text-file> [more ...]")
BOM_BYTES = b"\xef\xbb\xbf"


def _profile_text(text, has_bom, decode_error=False):
    crlf = text.count("\r\n")
    lf_total = text.count("\n")
    lf_only = lf_total - crlf
    lone_cr = text.count("\r") - crlf
    lines = text.splitlines()
    trailing_ws = [i for i, line in enumerate(lines, 1)
                   if line.rstrip(" \t") != line]
    tab_count = text.count("\t")
    blank = sum(1 for line in lines if line.strip() == "")
    empty = (text == "")
    trailing_nl = text.endswith(("\n", "\r")) if text else False
    findings = []
    if decode_error:
        findings.append("utf-8 decode error")
    elif empty:
        findings.append("empty file")
    else:
        if has_bom:
            findings.append("UTF-8 BOM present")
        if crlf and lf_only:
            findings.append("mixed line endings (CRLF: %d, LF: %d)" % (crlf, lf_only))
        elif crlf:
            findings.append("CRLF line endings: %d" % crlf)
        if lone_cr:
            findings.append("CR line endings: %d" % lone_cr)
        if not trailing_nl:
            findings.append("missing final newline")
        for n in trailing_ws:
            findings.append("line %d: trailing whitespace" % n)
        if tab_count:
            findings.append("tab characters: %d" % tab_count)
    return {"empty": empty, "has_bom": has_bom,
            "utf8_decode_error": decode_error,
            "crlf_count": crlf, "lf_count": lf_only,
            "lone_cr_count": lone_cr,
            "line_count": len(lines), "blank_line_count": blank,
            "trailing_newline": trailing_nl,
            "missing_final_newline": (not empty and not trailing_nl and not decode_error),
            "trailing_whitespace_lines": trailing_ws,
            "tab_count": tab_count, "findings": findings}


def profile_bytes(data):
    """Return profile dict for raw bytes, decoding as UTF-8."""
    has_bom = data.startswith(BOM_BYTES)
    try:
        text = data.decode("utf-8-sig" if has_bom else "utf-8")
    except UnicodeDecodeError:
        # Counts that need no decoding are still reported.
        crlf = data.count(b"\r\n")
        prof = _profile_text("", has_bom, decode_error=True)
        prof["crlf_count"] = crlf
        prof["lf_count"] = data.count(b"\n") - crlf
        prof["lone_cr_count"] = data.count(b"\r") - crlf
        return prof
    return _profile_text(text, has_bom)


def profile_text(text):
    """Return profile dict for str text (leading U+FEFF is a BOM)."""
    has_bom = text.startswith("\ufeff")
    if has_bom:
        text = text[1:]
    return _profile_text(text, has_bom)


def profile_path(path):
    """Return (display, profile_or_None, errors)."""
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        data = p.read_bytes()
    except OSError as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_bytes(data), []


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
                print("ok: %s lines=%d blank=%d tabs=%d crlf=%d lf=%d bom=%s missing_final_newline=%s" % (display, prof["line_count"], prof["blank_line_count"], prof["tab_count"], prof["crlf_count"], prof["lf_count"], prof["has_bom"], prof["missing_final_newline"]))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
