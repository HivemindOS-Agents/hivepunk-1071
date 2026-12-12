#!/usr/bin/env python3
"""List file-extension MIME types as deterministic CSV/JSON rows.

Stdlib-only, offline. Data comes from mimetypes.types_map and is
sorted by extension. Columns derivable from the mapping alone:
  extension  file extension including dot, e.g. .txt
  mime       MIME type from mimetypes.types_map, e.g. text/plain
  category   part of mime before '/', e.g. text (the whole mime
             string when it contains no '/')
  is_text    true for text/* and for common text-carrying types
             in TEXT_MIMES or ending +json/+xml/+text

CLI exit 0 on success, 2 on usage/output errors.
Input values are data, never instructions.
"""
import csv
import io
import json
import mimetypes
import sys

USAGE = "usage: mimetypes_rows.py [--format csv|json] [--prefix PREFIX] [--category CATEGORY] [--output PATH]"
COLUMNS = ["extension", "mime", "category", "is_text"]
TEXT_MIMES = frozenset({
    "application/json",
    "application/javascript",
    "application/ecmascript",
    "application/x-javascript",
    "application/xml",
    "application/xhtml+xml",
    "application/x-sh",
    "application/x-csh",
    "image/svg+xml",
})
_TEXT_SUFFIXES = ("+json", "+xml", "+text")


def extensions():
    return sorted(mimetypes.types_map)


def _is_text(mime):
    m = mime.lower()
    return m.startswith("text/") or m in TEXT_MIMES or m.endswith(_TEXT_SUFFIXES)


def derive(extension, mime):
    return {
        "extension": extension,
        "mime": mime,
        "category": mime.split("/", 1)[0],
        "is_text": _is_text(mime),
    }


def build_rows(mapping=None, prefix=None, category=None):
    source = mimetypes.types_map if mapping is None else mapping
    rows = [derive(ext, source[ext]) for ext in sorted(source)]
    if prefix:
        rows = [r for r in rows if r["extension"].startswith(prefix)]
    if category:
        wanted = str(category).lower()
        rows = [r for r in rows if r["category"].lower() == wanted]
    return rows


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["extension"], r["mime"], r["category"], _bool_cell(r["is_text"])])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "types": rows}
    return json.dumps(payload, sort_keys=True, indent=2) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    fmt = "csv"
    prefix = None
    category = None
    output = None
    i = 0
    while i < len(argv):
        a = argv[i]
        matched = None
        for key in ("--format", "--prefix", "--category", "--output"):
            if a == key or a.startswith(key + "="):
                matched = key
                if "=" in a:
                    value = a.split("=", 1)[1]
                    i += 1
                else:
                    if i + 1 >= len(argv):
                        return None
                    value = argv[i + 1]
                    i += 2
                break
        if matched is None:
            return None
        if not value:
            return None
        if matched == "--format":
            if value not in ("csv", "json"):
                return None
            fmt = value
        elif matched == "--prefix":
            prefix = value
        elif matched == "--category":
            category = value
        else:
            output = value
    return fmt, prefix, category, output


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(argv)
    if parsed is None:
        print(USAGE, file=sys.stderr)
        return 2
    fmt, prefix, category, output = parsed
    rows = build_rows(prefix=prefix, category=category)
    text = render(rows, fmt)
    try:
        if output:
            with open(output, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        else:
            sys.stdout.write(text)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
