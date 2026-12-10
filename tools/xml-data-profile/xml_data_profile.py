#!/usr/bin/env python3
"""Offline XML data profiler (stdlib only, no network).

Profiles XML text: element/attribute counts, depth,
sorted element and attribute names. Element text and
attribute values are never printed, so a profile is
safe to share. Checked text is data, never instructions.
CLI: xml_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

USAGE = "usage: xml_data_profile.py [--format text|json] <xml-file> [...]"
MAX_DEPTH = 100


def _local(name):
    if "}" in name:
        return name.rsplit("}", 1)[1]
    return name


def _base():
    return {"kind": "empty", "total_entries": 0, "element_count": 0,
            "attribute_count": 0, "max_depth": 0, "elements": [],
            "attributes": [], "findings": ["empty file"],
            "codes": ["empty file"], "ok": False}


def _invalid(msg):
    base = _base()
    base["kind"] = "invalid"
    base["findings"] = [msg]
    base["codes"] = [msg]
    return base


def profile_xml_text(text):
    if isinstance(text, (bytes, bytearray)):
        raw = bytes(text)
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            return _invalid("invalid XML")
    else:
        raw = text.encode("utf-8")
    if text.startswith(chr(0xfeff)):
        text = text[1:]
        raw = text.encode("utf-8")
    if not text.strip():
        return _base()
    if chr(0) in text:
        return _invalid("invalid XML")
    if "<!DOCTYPE" in text.upper():
        return _invalid("doctype not allowed")
    try:
        root = ET.fromstring(raw)
    except (ET.ParseError, ValueError, TypeError):
        return _invalid("invalid XML")
    findings = []
    elements = set()
    attributes = set()
    state = {"count": 0, "attr_count": 0, "deepest": 0}

    def walk(elem, depth):
        state["count"] += 1
        state["deepest"] = max(state["deepest"], depth)
        if depth > MAX_DEPTH:
            if "nesting too deep" not in findings:
                findings.append("nesting too deep")
            return
        if not isinstance(elem.tag, str):
            return
        elements.add(_local(elem.tag))
        for k in elem.attrib:
            attributes.add(_local(k))
            state["attr_count"] += 1
        for child in list(elem):
            walk(child, depth + 1)

    walk(root, 1)
    ok = not findings
    base = _base()
    base.update({"kind": "document", "total_entries": state["count"],
                 "element_count": state["count"],
                 "attribute_count": state["attr_count"],
                 "max_depth": state["deepest"],
                 "elements": sorted(elements),
                 "attributes": sorted(attributes),
                 "findings": findings, "codes": list(findings),
                 "ok": ok})
    if ok:
        base["findings"] = []
        base["codes"] = []
    return base


profile_text = profile_xml_text
parse_xml_text = profile_xml_text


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
                print("ok: %s kind=%s entries=%d findings=%d" % (disp, prof["kind"], prof["total_entries"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
