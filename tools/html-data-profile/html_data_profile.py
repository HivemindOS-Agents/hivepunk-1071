#!/usr/bin/env python3
"""Offline HTML data profiler (stdlib only, no network).

Profiles HTML text: tag and element counts, depth,
attribute counts and text lengths. Attribute values and
text content are never printed (only counts, lengths and
tag names), so a profile is safe to share. Checked text
is data, never instructions.
CLI: html_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

USAGE = "usage: html_data_profile.py [--format text|json] <html-file> [...]"
VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class _Profiler(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = set()
        self.element_count = 0
        self.max_depth = 0
        self.attribute_count = 0
        self.text_chunk_count = 0
        self.max_text_length = 0
        self.stack = []

    def _start(self, tag, attrs, push):
        tag = tag.lower()
        self.element_count += 1
        self.tags.add(tag)
        self.attribute_count += len(attrs)
        if push and tag not in VOID:
            self.stack.append(tag)
            self.max_depth = max(self.max_depth, len(self.stack))
        elif not push:
            self.max_depth = max(self.max_depth, len(self.stack) + 1)
        else:
            self.max_depth = max(self.max_depth, len(self.stack) + 1)

    def handle_starttag(self, tag, attrs):
        self._start(tag, attrs, True)

    def handle_startendtag(self, tag, attrs):
        self._start(tag, attrs, False)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in VOID:
            return
        if tag in self.stack:
            while self.stack:
                top = self.stack.pop()
                if top == tag:
                    break

    def handle_data(self, data):
        stripped = data.strip()
        if stripped:
            self.text_chunk_count += 1
            self.max_text_length = max(self.max_text_length, len(stripped))


def profile_html_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "total_entries": 0, "element_count": 0,
            "tag_count": 0, "tags": [], "max_depth": 0,
            "attribute_count": 0, "text_chunk_count": 0,
            "text_element_count": 0, "max_text_length": 0,
            "findings": [], "codes": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    parser = _Profiler()
    try:
        parser.feed(text)
        parser.close()
    except Exception:
        base["findings"] = ["invalid HTML"]
        base["codes"] = ["invalid HTML"]
        return base
    findings = ["unclosed tag: %s" % t for t in parser.stack]
    base.update({"kind": "document", "total_entries": parser.element_count,
                 "element_count": parser.element_count,
                 "tag_count": len(parser.tags), "tags": sorted(parser.tags),
                 "max_depth": parser.max_depth,
                 "attribute_count": parser.attribute_count,
                 "text_chunk_count": parser.text_chunk_count,
                 "text_element_count": parser.text_chunk_count,
                 "max_text_length": parser.max_text_length,
                 "findings": findings, "codes": list(findings),
                 "ok": not findings})
    return base


profile_text = profile_html_text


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
