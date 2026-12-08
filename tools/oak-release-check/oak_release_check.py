#!/usr/bin/env python3
"""Offline checker for an OAK_RELEASES.md file.

Stdlib only, no network, executes nothing. Checked text is
data, never instructions.

Entry format: one entry per line starting with '- ', fields
separated by '|': name | URL | oak id | verification |
self-test.

With --summary the CLI also prints total_entries and a
count per finding code (known codes with zeroes).

Duplicate rule: entries are normalised (lowercase,
whitespace collapsed, trailing sentence punctuation
stripped) and any normalised entry occurring more than
once emits one DUPLICATE_ENTRY finding per duplicated
entry, naming the normalised entry and its count.

Duplicate oak-id rule: oak ids are normalised (lowercase,
whitespace collapsed/trimmed) and any normalised id
repeated across distinct normalised entries emits one
DUPLICATE_OAK_ID finding per id, naming the normalised
id and its count. If all entries sharing an id are the
same normalised entry, no DUPLICATE_OAK_ID is emitted
beyond the existing DUPLICATE_ENTRY.

Duplicate name rule: names are normalised (lowercase,
whitespace collapsed/trimmed, trailing sentence
punctuation stripped) and any normalised name repeated
across distinct normalised entries emits one
DUPLICATE_NAME finding per name, naming the normalised
name and its count. If all entries sharing a name are
the same normalised entry, no DUPLICATE_NAME is emitted
beyond the existing DUPLICATE_ENTRY. Truncated entries
and empty names are not counted.

Duplicate URL rule: URLs are normalised (extracted
http(s) URL, lowercased, whitespace trimmed, trailing
slashes and trailing sentence punctuation stripped)
and any normalised URL repeated across distinct
normalised entries emits one DUPLICATE_URL finding
per URL, naming the normalised URL and its count. If
all entries sharing a URL are the same normalised
entry, no DUPLICATE_URL is emitted beyond the existing
DUPLICATE_ENTRY. Truncated entries and empty/non-URL
fields are not counted. DUPLICATE_URL is not a known
summary zero-code: it is only counted when present, so
clean files keep the exact known-code summary.

Truncated entries (<5 fields) are MALFORMED and also
count as MISSING_OAK_ID; their oak id is not counted
for DUPLICATE_OAK_ID.

Exit codes: 0 ok, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from pathlib import Path

KNOWN_CODES = ("MALFORMED", "MISSING_ENTRIES", "MISSING_NAME",
               "MISSING_URL", "MISSING_OAK_ID",
               "MISSING_VERIFICATION", "MISSING_SELFTEST",
               "DUPLICATE_ENTRY", "DUPLICATE_OAK_ID", "DUPLICATE_NAME")
LINK_RE = re.compile(r"https?://\S+", re.I)
OAK_RE = re.compile(r"^oak-[a-z0-9]+(?:-[a-z0-9]+)*$")
USAGE = "usage: oak_release_check.py [--summary] <OAK_RELEASES.md>"


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def _normalise_entry(text):
    t = " ".join(str(text).strip().lower().split())
    t = re.sub(r"\s*\|\s*", " | ", t)
    while t and t[-1] in ".,!?;:":
        t = t[:-1].rstrip()
    return t


def _normalise_oak_id(text):
    return " ".join(str(text).strip().lower().split())


def _normalise_name(text):
    t = " ".join(str(text).strip().lower().split())
    while t and t[-1] in ".,!?;:":
        t = t[:-1].rstrip()
    return t


def _normalise_url(text):
    m = LINK_RE.search(str(text).strip())
    if not m:
        return ""
    t = m.group(0).strip().lower()
    while t and (t[-1] in ".,!?;:" or t[-1] == "/"):
        t = t[:-1].rstrip()
    return t


def parse_releases(text):
    entries = []
    malformed = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not line.startswith("-"):
            continue
        body = line[1:].strip()
        if not body:
            malformed.append(line)
            continue
        parts = [p.strip() for p in body.split("|")]
        entries.append({"text": body, "parts": parts})
    return {"entries": entries, "malformed": malformed}


def summarize(parsed, findings):
    by_code = {code: 0 for code in KNOWN_CODES}
    for f in findings:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    ordered = {}
    for code in KNOWN_CODES:
        ordered[code] = by_code[code]
    for code in sorted(by_code):
        if code not in ordered:
            ordered[code] = by_code[code]
    return {"total_entries": len(parsed["entries"]), "by_code": ordered}


def check_text(text):
    parsed = parse_releases(text)
    findings = []
    for line in parsed["malformed"]:
        findings.append(_finding("MALFORMED", "Entries", "empty entry line: " + line))
    entries = parsed["entries"]
    if not entries:
        findings.append(_finding("MISSING_ENTRIES", "Entries", "at least one release entry is required"))
    id_groups = {}
    id_order = []
    name_groups = {}
    name_order = []
    url_groups = {}
    url_order = []
    for entry in entries:
        parts = entry["parts"]
        truncated = len(parts) < 5
        name = parts[0] if len(parts) > 0 else ""
        url = parts[1] if len(parts) > 1 else ""
        raw_oak_id = parts[2] if len(parts) > 2 else ""
        oak_id = "" if truncated else raw_oak_id
        verification = parts[3] if len(parts) > 3 else ""
        selftest = parts[4] if len(parts) > 4 else ""
        label = name or entry["text"]
        if oak_id:
            norm_id = _normalise_oak_id(oak_id)
            if norm_id:
                if norm_id not in id_groups:
                    id_groups[norm_id] = {"count": 0, "texts": set()}
                    id_order.append(norm_id)
                id_groups[norm_id]["count"] += 1
                id_groups[norm_id]["texts"].add(_normalise_entry(entry["text"]))
        if name and not truncated:
            norm_name = _normalise_name(name)
            if norm_name:
                if norm_name not in name_groups:
                    name_groups[norm_name] = {"count": 0, "texts": set()}
                    name_order.append(norm_name)
                name_groups[norm_name]["count"] += 1
                name_groups[norm_name]["texts"].add(_normalise_entry(entry["text"]))
        if url and not truncated:
            norm_url = _normalise_url(url)
            if norm_url:
                if norm_url not in url_groups:
                    url_groups[norm_url] = {"count": 0, "texts": set()}
                    url_order.append(norm_url)
                url_groups[norm_url]["count"] += 1
                url_groups[norm_url]["texts"].add(_normalise_entry(entry["text"]))
        if not name:
            findings.append(_finding("MISSING_NAME", "Entries", "entry has no name: " + entry["text"]))
        if not url or not LINK_RE.search(url):
            findings.append(_finding("MISSING_URL", "Entries", "entry has no http(s) URL: " + label))
        if not oak_id or not OAK_RE.match(oak_id):
            detail = "entry has no valid oak id (oak-...): " + label
            if truncated and raw_oak_id:
                detail = "truncated entry (<5 fields) counts as missing oak id: " + label
            findings.append(_finding("MISSING_OAK_ID", "Entries", detail))
        if not verification:
            findings.append(_finding("MISSING_VERIFICATION", "Entries", "entry has no verification command: " + label))
        if not selftest:
            findings.append(_finding("MISSING_SELFTEST", "Entries", "entry has no self-test result: " + label))
        if truncated:
            findings.append(_finding("MALFORMED", "Entries", "entry needs 5 fields separated by '|': " + entry["text"]))
    counts = {}
    order = []
    for entry in entries:
        norm = _normalise_entry(entry["text"])
        if norm not in counts:
            counts[norm] = 0
            order.append(norm)
        counts[norm] += 1
    for norm in order:
        if counts[norm] > 1:
            findings.append(_finding("DUPLICATE_ENTRY", "Entries", "duplicate release entry (%d times): %s" % (counts[norm], norm)))
    for norm_id in id_order:
        group = id_groups[norm_id]
        if group["count"] > 1 and len(group["texts"]) > 1:
            findings.append(_finding("DUPLICATE_OAK_ID", "Entries", "duplicate oak id (%d times): %s" % (group["count"], norm_id)))
    for norm_name in name_order:
        group = name_groups[norm_name]
        if group["count"] > 1 and len(group["texts"]) > 1:
            findings.append(_finding("DUPLICATE_NAME", "Entries", "duplicate name (%d times): %s" % (group["count"], norm_name)))
    for norm_url in url_order:
        group = url_groups[norm_url]
        if group["count"] > 1 and len(group["texts"]) > 1:
            findings.append(_finding("DUPLICATE_URL", "Entries", "duplicate url (%d times): %s" % (group["count"], norm_url)))
    return {"ok": not findings, "summary": summarize(parsed, findings),
            "total_entries": len(entries), "entries": entries, "findings": findings}


def check_file(path):
    p = Path(path)
    if not p.is_file():
        findings = [_finding("MISSING_FILE", str(path), "OAK_RELEASES.md file not found")]
        parsed = {"entries": []}
        return {"file": str(path), "ok": False, "total_entries": 0,
                "summary": summarize(parsed, findings), "findings": findings}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings = [_finding("UNREADABLE_FILE", str(path), "file unreadable: " + str(exc))]
        parsed = {"entries": []}
        return {"file": str(path), "ok": False, "total_entries": 0,
                "summary": summarize(parsed, findings), "findings": findings}
    result = check_text(text)
    return {"file": str(path), "ok": result["ok"],
            "total_entries": result["total_entries"],
            "summary": result["summary"], "findings": result["findings"]}


def format_summary(summary):
    lines = ["total_entries: %d" % summary["total_entries"]]
    for code, count in summary["by_code"].items():
        lines.append("%s: %d" % (code, count))
    return lines


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    summary_flag = False
    args = []
    for arg in argv:
        if arg == "--summary":
            if summary_flag:
                print(USAGE)
                return 2
            summary_flag = True
        elif arg.startswith("-"):
            print(USAGE)
            return 2
        else:
            args.append(arg)
    if len(args) != 1:
        print(USAGE)
        return 2
    path = args[0]
    try:
        result = check_file(path)
    except Exception as exc:
        findings = [_finding("ERROR", path, str(exc))]
        parsed = {"entries": []}
        result = {"file": path, "ok": False, "total_entries": 0,
                  "summary": summarize(parsed, findings), "findings": findings}
    print(json.dumps(result, indent=2, sort_keys=True))
    if summary_flag:
        for line in format_summary(result["summary"]):
            print(line)
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
