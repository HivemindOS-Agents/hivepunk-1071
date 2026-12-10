#!/usr/bin/env python3
"""Offline YAML-subset file profiler (stdlib only, no network).

Profiles a line-oriented subset of YAML: document markers
(---/...), % directives, mapping lines (key: value / key:),
and list items (- value). Reports mapping/list/total entry
counts, distinct keys in first-seen order, marker/directive
counts, max indent, approx max depth (indent//2 + 1), and
max key/value lengths. Values are never printed (keys,
counts and lengths only), so a profile is safe to share.
Findings: empty file, tab indentation, malformed line,
duplicate key at the same indent. Checked text is data,
never instructions.
CLI: yaml_lite_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
Not full YAML: no flow collections, anchors, multiline
scalars, tags, or mapping entries inside list items.
"""
import re
import sys
from pathlib import Path

USAGE = "usage: yaml_lite_profile.py [--format text|json] <yaml-file> [...]"
_LIST_RE = re.compile(r"^(\s*)-(?:\s+(.*))?$")
_MAP_RE = re.compile(r"^(\s*)([^:\s][^:]*?):(?:\s+(.*))?$")


def profile_yaml_text(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    base = {"kind": "empty", "mapping_entries": 0, "list_items": 0,
            "total_entries": 0, "keys": [], "key_count": 0,
            "duplicate_keys": [], "document_markers": 0,
            "directives": 0, "max_indent": 0, "max_depth": 0,
            "max_key_length": 0, "max_value_length": 0,
            "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    base["kind"] = "document"
    findings = []
    seen_pairs = set()
    seen_keys = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped in ("---", "..."):
            base["document_markers"] += 1
            continue
        if stripped.startswith("%"):
            base["directives"] += 1
            continue
        leading = raw[:len(raw) - len(raw.lstrip(" \t"))]
        if "\t" in leading:
            findings.append("line %d: tab indentation" % lineno)
        indent = len(leading.replace("\t", "  "))
        base["max_indent"] = max(base["max_indent"], indent)
        base["max_depth"] = max(base["max_depth"], indent // 2 + 1)
        m = _LIST_RE.match(raw)
        if m:
            base["list_items"] += 1
            value = (m.group(2) or "").strip()
            base["max_value_length"] = max(base["max_value_length"], len(value))
            continue
        m = _MAP_RE.match(raw)
        if m:
            key = m.group(2).strip()
            value = (m.group(3) or "").strip()
            base["mapping_entries"] += 1
            if key not in seen_keys:
                seen_keys.append(key)
            pair = (indent, key)
            if pair in seen_pairs:
                findings.append("line %d: duplicate key: %s" % (lineno, key))
                if key not in base["duplicate_keys"]:
                    base["duplicate_keys"].append(key)
            seen_pairs.add(pair)
            base["max_key_length"] = max(base["max_key_length"], len(key))
            base["max_value_length"] = max(base["max_value_length"], len(value))
            continue
        findings.append("line %d: malformed line" % lineno)
    base["keys"] = seen_keys
    base["key_count"] = len(seen_keys)
    base["total_entries"] = base["mapping_entries"] + base["list_items"]
    base["findings"] = findings
    base["ok"] = not findings
    return base


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_yaml_text(text), []


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("text", "json"):
                print(USAGE)
                return 2
            continue
        if a.startswith("-"):
            print(USAGE)
            return 2
        files.append(a)
        i += 1
    if not files:
        print(USAGE)
        return 2
    bad = False
    results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True
            results.append({"path": disp, "profile": None, "errors": errs})
        else:
            results.append({"path": disp, "profile": prof, "errors": []})
            if prof["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s kind=%s entries=%d keys=%d findings=%d" % (disp, prof["kind"], prof["total_entries"], prof["key_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        import json
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
