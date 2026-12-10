#!/usr/bin/env python3
"""Offline XML data profiler (stdlib only, no network).

Profiles XML text: element and tag counts, depth, attribute
counts and text lengths. Element/attribute values and text
content are never printed (only counts, lengths and tag
names), so a profile is safe to share. Checked text is
data, never instructions.
CLI: xml_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

USAGE = "usage: xml_data_profile.py [--format text|json] <xml-file> [...]"


def _local(tag):
    if isinstance(tag, str) and "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag if isinstance(tag, str) else "unknown"


def profile_xml_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "root_tag": "", "total_entries": 0,
            "element_count": 0, "tag_count": 0, "tags": [],
            "max_depth": 0, "attribute_count": 0,
            "text_element_count": 0, "max_text_length": 0,
            "findings": [], "codes": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError as exc:
        pos = getattr(exc, "position", None)
        if pos:
            msg = "invalid XML at line %d, column %d" % (pos[0], pos[1])
        else:
            msg = "invalid XML"
        base["findings"] = [msg]
        base["codes"] = [msg]
        return base
    except ValueError:
        base["findings"] = ["invalid XML"]
        base["codes"] = ["invalid XML"]
        return base
    tags = set()
    elements = 0
    max_depth = 0
    attr_count = 0
    text_elements = 0
    max_text = 0
    stack = [(root, 1)]
    while stack:
        elem, depth = stack.pop()
        elements += 1
        max_depth = max(max_depth, depth)
        tags.add(_local(elem.tag))
        attr_count += len(elem.attrib)
        if elem.text and elem.text.strip():
            text_elements += 1
            max_text = max(max_text, len(elem.text.strip()))
        for child in list(elem):
            stack.append((child, depth + 1))
    base.update({"kind": "document", "root_tag": _local(root.tag),
                 "total_entries": elements, "element_count": elements,
                 "tag_count": len(tags), "tags": sorted(tags),
                 "max_depth": max_depth, "attribute_count": attr_count,
                 "text_element_count": text_elements,
                 "max_text_length": max_text,
                 "findings": [], "codes": [], "ok": True})
    return base


profile_text = profile_xml_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_xml_text(text), []


profile_file = profile_path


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
                print("ok: %s kind=%s elements=%d tags=%d findings=%d"
                      % (disp, prof["kind"], prof["element_count"],
                         prof["tag_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
