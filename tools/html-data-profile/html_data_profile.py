#!/usr/bin/env python3
"""Offline HTML data profiler (stdlib only, no network).

Profiles HTML text: element and tag counts, attribute
count, max depth, max text length and comment count.
Text and attribute values are never printed, so a
profile is safe to share. Checked text is data, never
instructions.
CLI: html_data_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

USAGE = "usage: html_data_profile.py [--format text|json] <html-file> [...]"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class _Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = set()
        self.element_count = 0
        self.attribute_count = 0
        self.max_depth = 0
        self.max_text_length = 0
        self.comment_count = 0
        self._stack = []

    def _record(self, tag):
        tag = tag.lower()
        self.tags.add(tag)
        self.element_count += 1
        return tag

    def handle_starttag(self, tag, attrs):
        tag = self._record(tag)
        self.attribute_count += len(attrs)
        if tag in VOID:
            self.max_depth = max(self.max_depth, len(self._stack) + 1)
            return
        self._stack.append(tag)
        self.max_depth = max(self.max_depth, len(self._stack))

    def handle_startendtag(self, tag, attrs):
        self._record(tag)
        self.attribute_count += len(attrs)
        self.max_depth = max(self.max_depth, len(self._stack) + 1)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in self._stack:
            while self._stack and self._stack[-1] != tag:
                self._stack.pop()
            if self._stack:
                self._stack.pop()

    def handle_data(self, data):
        stripped = data.strip()
        if stripped:
            self.max_text_length = max(self.max_text_length, len(stripped))

    def handle_comment(self, data):
        self.comment_count += 1


def profile_html_text(text):
    base = {"kind": "empty", "total_entries": 0, "element_count": 0,
            "tag_count": 0, "tags": [], "attribute_count": 0,
            "max_depth": 0, "max_text_length": 0, "comment_count": 0,
            "findings": [], "codes": [], "ok": False}
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    if not text.strip():
        base["findings"] = ["empty file"]
        base["codes"] = ["empty file"]
        return base
    collector = _Collector()
    try:
        collector.feed(text)
        collector.close()
    except Exception:
        base["findings"] = ["invalid HTML"]
        base["codes"] = ["invalid HTML"]
        return base
    base.update({"kind": "document", "total_entries": collector.element_count,
                 "element_count": collector.element_count,
                 "tag_count": len(collector.tags), "tags": sorted(collector.tags),
                 "attribute_count": collector.attribute_count,
                 "max_depth": collector.max_depth,
                 "max_text_length": collector.max_text_length,
                 "comment_count": collector.comment_count,
                 "findings": [], "codes": [], "ok": True})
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
                print("ok: %s kind=%s elements=%d tags=%d findings=%d" % (disp, prof["kind"], prof["element_count"], prof["tag_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
