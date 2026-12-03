#!/usr/bin/env python3
"""Offline share-pack writer for a caller-supplied dataset/tool list.

Reads only a local JSON file you pass. Writes a plain-text share
post draft (share_post.txt) and a Markdown table (table.md) into
an output directory. No network, no subprocess, stdlib only.
Input JSON: a list, or an object with "items": [...]. Each item:
{"name": str, "url": str, "description": str (optional),
 "kind": str (optional, default "dataset")}
Exit: 0 written, 2 usage/unreadable/invalid. Nothing is posted.
"""
import json
import re
import sys
from pathlib import Path

_URL_RE = re.compile(r"^https?://[^\s|]+$")
_WS_RE = re.compile(r"\s+")


def _clean(value):
    return _WS_RE.sub(" ", str(value)).strip()


def _field(item, key, default):
    if not isinstance(item, dict):
        return default
    value = item.get(key, default)
    if value is None or str(value) == "":
        return default
    return value


def _sort_key(item):
    return str(_field(item, "name", "")).lower()


def load_items(path):
    """Return (items, error). Items are normalised dicts."""
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return [], "%s: %s" % (type(exc).__name__, exc)
    try:
        data = json.loads(raw)
    except ValueError as exc:
        return [], "invalid JSON: %s" % exc
    if isinstance(data, dict):
        data = data.get("items", [])
    if not isinstance(data, list):
        return [], "top level must be a list or an object with 'items'"
    items, seen = [], set()
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            return [], "item %d is not an object" % i
        name = _clean(entry.get("name", ""))
        url = _clean(entry.get("url", ""))
        if not name:
            return [], "item %d missing name" % i
        if not _URL_RE.match(url):
            return [], "item %d url must start http:// or https:// with no spaces: %r" % (i, url)
        if url in seen:
            return [], "duplicate url: %s" % url
        seen.add(url)
        items.append({"name": name, "url": url,
                      "description": _clean(entry.get("description", "")) or "- \u2014",
                      "kind": _clean(entry.get("kind", "dataset")) or "dataset"})
    if not items:
        return [], "no items found"
    return items, None


def _md_cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def format_table(items):
    lines = ["| Name | Kind | URL | Description |", "| --- | --- | --- | --- |"]
    for it in sorted(items, key=_sort_key):
        lines.append("| %s | %s | %s | %s |" % (_md_cell(_field(it, "name", "")), _md_cell(_field(it, "kind", "dataset")), _md_cell(_field(it, "url", "")), _md_cell(_field(it, "description", "- \u2014"))))
    return "\n".join(lines) + "\n"


def format_post(items, title="Dataset / tool share pack"):
    lines = [title, "=" * len(title), "",
             "Offline share draft generated from a caller-supplied local list.",
             "Review and edit before sharing; nothing here was fetched or posted.", ""]
    for it in sorted(items, key=_sort_key):
        name = _field(it, "name", "")
        kind = _field(it, "kind", "dataset")
        url = _field(it, "url", "")
        desc = _field(it, "description", "- \u2014")
        lines.append("- %s (%s): %s" % (name, kind, url))
        if desc != "- \u2014":
            lines.append("  %s" % desc)
    lines += ["", "Count: %d item(s)." % len(items)]
    return "\n".join(lines) + "\n"


def write_pack(items, out_dir, title="Dataset / tool share pack"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    post = out / "share_post.txt"
    table = out / "table.md"
    post.write_text(format_post(items, title), encoding="utf-8")
    table.write_text(format_table(items), encoding="utf-8")
    return post, table


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    out_dir, title, inp = ".", "Dataset / tool share pack", None
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--out", "--title") and i + 1 < len(args):
            if a == "--out":
                out_dir = args[i + 1]
            else:
                title = args[i + 1]
            i += 2
        elif not a.startswith("-") and inp is None:
            inp = a
            i += 1
        else:
            print("usage: python3 dataset_share_pack.py INPUT.json [--out DIR] [--title TITLE]")
            return 2
    if inp is None:
        print("usage: python3 dataset_share_pack.py INPUT.json [--out DIR] [--title TITLE]")
        return 2
    items, err = load_items(inp)
    if err:
        print("error: %s" % err)
        return 2
    post, table = write_pack(items, out_dir, title)
    print("wrote: %s" % post)
    print("wrote: %s" % table)
    print("items: %d" % len(items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
