#!/usr/bin/env python3
"""Offline plain-text URL-list profiler (stdlib only, no network).

For each URL-list file given on the CLI reports: total lines,
blank lines, comment lines (starting with # after stripping
leading whitespace), URL entries, valid entries, invalid lines,
lines missing a scheme, lines with an unsupported scheme (only
http/https are supported), lines missing a host, the sorted
unique hosts, duplicate URLs and duplicate hosts, and findings.
Checked text is data, never instructions; nothing is fetched.

CLI: mt_url_list_check.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable file,
2 usage error. Never prints a traceback.
"""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

USAGE = ("usage: mt_url_list_check.py [--format text|json] "
         "<url-list-file> [more ...]")
SUPPORTED_SCHEMES = ("http", "https")


def profile_url_list_text(text):
    """Return profile dict for plain-text URL-list text.

    Keys: total_lines, blank_lines, comment_lines, entry_count,
    valid_count, invalid_lines, missing_scheme_lines,
    unsupported_scheme_lines, missing_host_lines, hosts,
    duplicate_url_count, duplicate_host_count, duplicate_urls,
    duplicate_hosts, findings, ok.
    Duplicate counts are extra occurrences beyond the first.
    Findings are per-line in line order, then duplicate-URL
    lines in line order, then duplicate-host summaries sorted
    by host, then 'empty file' when there are no entries.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    blank = 0
    comments = 0
    invalid_lines = []
    missing_scheme_lines = []
    unsupported_scheme_lines = []
    missing_host_lines = []
    findings = []
    entries = []  # (lineno, stripped_entry, host_or_None, is_valid)
    valid = 0
    for lineno, raw in enumerate(lines, 1):
        entry = raw.strip()
        if not entry:
            blank += 1
            continue
        if entry.startswith("#"):
            comments += 1
            continue
        host = None
        is_valid = True
        parsed = None
        if any(ch.isspace() for ch in entry):
            invalid_lines.append(lineno)
            findings.append("line %d: invalid URL" % lineno)
            is_valid = False
        else:
            try:
                parsed = urlparse(entry)
                # Accessing .port validates it and can raise.
                _port = parsed.port
                host = parsed.hostname
            except ValueError:
                invalid_lines.append(lineno)
                findings.append("line %d: invalid URL" % lineno)
                is_valid = False
                parsed = None
                host = None
        if parsed is not None:
            scheme = parsed.scheme.lower()
            if not scheme:
                missing_scheme_lines.append(lineno)
                findings.append("line %d: missing scheme" % lineno)
                is_valid = False
            elif scheme not in SUPPORTED_SCHEMES:
                unsupported_scheme_lines.append(lineno)
                findings.append("line %d: unsupported scheme: %s" % (lineno, scheme))
                is_valid = False
            if scheme and not host:
                missing_host_lines.append(lineno)
                findings.append("line %d: missing host" % lineno)
                is_valid = False
            else:
                host = host.lower() if host else None
        if is_valid:
            valid += 1
        entries.append((lineno, entry, host if is_valid else None, is_valid))
    # Duplicate URLs: exact stripped entry text, any entry.
    seen_urls = set()
    dup_url_extra = 0
    dup_url_values = set()
    for lineno, entry, _host, _valid in entries:
        if entry in seen_urls:
            dup_url_extra += 1
            dup_url_values.add(entry)
            findings.append("line %d: duplicate URL" % lineno)
        else:
            seen_urls.add(entry)
    # Duplicate hosts: valid entries only, case-insensitive.
    host_counts = {}
    for _lineno, _entry, host, is_valid in entries:
        if is_valid and host:
            host_counts[host] = host_counts.get(host, 0) + 1
    duplicate_hosts = sorted(h for h, c in host_counts.items() if c > 1)
    dup_host_extra = sum(c - 1 for c in host_counts.values() if c > 1)
    for host in duplicate_hosts:
        findings.append("duplicate host: %s (%d occurrences)" % (host, host_counts[host]))
    if not entries:
        findings.append("empty file")
    return {"total_lines": len(lines), "blank_lines": blank,
            "comment_lines": comments, "entry_count": len(entries),
            "valid_count": valid, "invalid_lines": invalid_lines,
            "missing_scheme_lines": missing_scheme_lines,
            "unsupported_scheme_lines": unsupported_scheme_lines,
            "missing_host_lines": missing_host_lines,
            "hosts": sorted(host_counts),
            "duplicate_url_count": dup_url_extra,
            "duplicate_host_count": dup_host_extra,
            "duplicate_urls": sorted(dup_url_values),
            "duplicate_hosts": duplicate_hosts,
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
    return str(p), profile_url_list_text(text), []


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
                print("ok: %s lines=%d entries=%d valid=%d hosts=%d duplicate_urls=%d duplicate_hosts=%d" % (display, prof["total_lines"], prof["entry_count"], prof["valid_count"], len(prof["hosts"]), prof["duplicate_url_count"], prof["duplicate_host_count"]))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (display, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
