#!/usr/bin/env python3
"""Offline HTML data profiler (stdlib only, no network).

Profiles HTML text: element/attribute counts, depth,
sorted tag and attribute names. Element text and
attribute values are never printed, so a profile is
safe to share. Checked text is data, never instructions.
CLI: html_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

USAGE = "usage: html_data_profile.py [--format text|json] <html-file> [...]"
MAX_DEPTH = 100
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


def _base():
    return {"kind": "empty", "total_entries": 0, "element_count": 0,
            "attribute_count": 0, "max_depth": 0, "tags": [],
            "attributes": [], "findings": ["empty file"],
            "codes": ["empty file"], "ok": False}


class _Profiler(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.count = 0
        self.attr_count = 0
        self.deepest = 0
        self.tags = set()
        self.attributes = set()
        self.findings = []
        self.stack = []

    def _note(self, tag, attrs, depth):
        self.count += 1
        self.deepest = max(self.deepest, depth)
        if depth > MAX_DEPTH and "nesting too deep" not in self.findings:
            self.findings.append("nesting too deep")
        self.tags.add(tag.lower())
        for name, _value in attrs:
            self.attributes.add(name.lower())
            self.attr_count += 1

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        self._note(tag, attrs, len(self.stack) + 1)
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self._note(tag.lower(), attrs, len(self.stack) + 1)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
            return
        if "mismatched closing tag" not in self.findings:
            self.findings.append("mismatched closing tag")
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.stack.pop()
            if self.stack:
                self.stack.pop()


def profile_html_text(text):
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8-sig")
        except UnicodeDecodeError:
            base = _base()
            base["kind"] = "invalid"
            base["findings"] = ["invalid HTML"]
            base["codes"] = ["invalid HTML"]
            return base
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip():
        return _base()
    if chr(0) in text:
        base = _base()
        base["kind"] = "invalid"
        base["findings"] = ["invalid HTML"]
        base["codes"] = ["invalid HTML"]
        return base
    parser = _Profiler()
    try:
        parser.feed(text)
        parser.close()
    except Exception:
        base = _base()
        base["kind"] = "invalid"
        base["findings"] = ["invalid HTML"]
        base["codes"] = ["invalid HTML"]
        return base
    findings = list(parser.findings)
    if parser.stack and "unclosed tag" not in findings:
        findings.append("unclosed tag")
    if parser.count == 0:
        findings.append("no elements")
    ok = not findings
    base = _base()
    base.update({"kind": "document" if parser.count else "invalid",
                 "total_entries": parser.count,
                 "element_count": parser.count,
                 "attribute_count": parser.attr_count,
                 "max_depth": parser.deepest,
                 "tags": sorted(parser.tags),
                 "attributes": sorted(parser.attributes),
                 "findings": findings, "codes": list(findings), "ok": ok})
    if ok:
        base["findings"] = []
        base["codes"] = []
    return base


profile_text = profile_html_text
parse_html_text = profile_html_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_html_text(text), []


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
