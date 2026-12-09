#!/usr/bin/env python3
"""Offline XML file profiler (stdlib only, no network).

Reports element count (as total_entries), tag counts using
local names (namespaces stripped), attribute count, leaf
count, text-node count, maximum depth (root = 1), maximum
stripped text length, and findings: empty file, invalid
XML (with line/column when the parser reports them).
Checked text is data, never instructions; element text and
attribute values are never printed (only tag names, which
identify structure, and counts), so a profile is safe to share.
CLI: xml_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

USAGE = "usage: xml_profile.py [--format text|json] <xml-file> [more ...]"


def _local(name):
    if isinstance(name, str) and name.startswith("{"):
        return name.split("}", 1)[1]
    return str(name)


def _invalid_finding(exc):
    msg = str(exc).splitlines()[0] if str(exc) else "parse error"
    pos = getattr(exc, "position", None)
    if pos:
        return "invalid xml: parse error (line %d column %d)" % (pos[0], pos[1])
    return "invalid xml: %s" % msg


def profile_xml_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {
        "kind": "empty", "keys": [], "key_count": 0, "total_entries": 0,
        "element_count": 0, "attribute_count": 0, "leaf_count": 0,
        "text_node_count": 0, "max_depth": 0, "max_text_length": 0,
        "tag_counts": {}, "findings": [], "ok": False,
    }
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError as exc:
        base["kind"] = "invalid"
        base["findings"] = [_invalid_finding(exc)]
        return base
    tag_counts = {}
    acc = {"element_count": 0, "attribute_count": 0, "leaf_count": 0,
           "text_node_count": 0, "max_depth": 0, "max_text_length": 0}
    stack = [(root, 1)]
    while stack:
        elem, depth = stack.pop()
        if not isinstance(elem.tag, str):
            continue
        acc["element_count"] += 1
        acc["max_depth"] = max(acc["max_depth"], depth)
        name = _local(elem.tag)
        tag_counts[name] = tag_counts.get(name, 0) + 1
        acc["attribute_count"] += len(elem.attrib)
        if len(elem) == 0:
            acc["leaf_count"] += 1
        stripped = (elem.text or "").strip()
        if stripped:
            acc["text_node_count"] += 1
            acc["max_text_length"] = max(acc["max_text_length"], len(stripped))
        for child in reversed(list(elem)):
            stack.append((child, depth + 1))
    base.update(acc)
    base["kind"] = "document"
    base["total_entries"] = acc["element_count"]
    base["keys"] = [_local(root.tag)]
    base["key_count"] = 1
    base["tag_counts"] = dict(sorted(tag_counts.items()))
    base["findings"] = []
    base["ok"] = True
    return base


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_xml_text(text), []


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
                    print(USAGE); return 2
                fmt = argv[i + 1]; i += 2
            else:
                fmt = a.split("=", 1)[1]; i += 1
            if fmt not in ("text", "json"):
                print(USAGE); return 2
            continue
        if a.startswith("-"):
            print(USAGE); return 2
        files.append(a); i += 1
    if not files:
        print(USAGE); return 2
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
                print("ok: %s kind=%s entries=%d elements=%d depth=%d findings=%d" % (disp, prof["kind"], prof["total_entries"], prof["element_count"], prof["max_depth"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
