#!/usr/bin/env python3
"""List known MIME types as rows, sorted by extension then type.

Stdlib-only, offline. Source data is Python's own mimetypes
tables (types_map + common_types), or, with --guess FILE,
the guessed type(s) for FILE. guess_all_types is used when
available; on Python versions where it was removed, the
single-type guessers guess_file_type / guess_type are used
as a fallback. Each row:
  extension  e.g. ".txt" (lower-case, leading dot; "" if none)
  type       e.g. "text/plain"
  category   part before "/" in type, or "" if there is no "/"
  is_text    true/false where determinable, else null (JSON)
             / empty (CSV). See derive_is_text.

Filters: --prefix TYPEPREFIX (type startswith), --suffix EXT
(extension startswith, dot optional), --category CAT,
--text-only (is_text is true only).

Exit 0 on success, 2 on usage/output errors.
"""
import csv
import io
import json
import mimetypes
import os
import sys

USAGE = ("usage: mime_rows.py [--format csv|json] [--prefix P] "
         "[--suffix S] [--category C] [--text-only] "
         "[--guess FILENAME] [--output PATH]")
FIELDS = ["extension", "type", "category", "is_text"]

TEXT_APPLICATION = {
    "application/ecmascript", "application/javascript",
    "application/json", "application/toml", "application/x-javascript",
    "application/x-sh", "application/xml", "application/yaml",
    "application/x-yaml",
}
BINARY_APPLICATION = {
    "application/erlang", "application/gzip", "application/java-archive",
    "application/msword", "application/octet-stream",
    "application/ogg", "application/pdf", "application/vnd.ms-excel",
    "application/vnd.ms-powerpoint", "application/vnd.oasis.opendocument.text",
    "application/x-7z-compressed", "application/x-bzip2",
    "application/x-executable", "application/x-gtar",
    "application/x-mach-binary", "application/x-shockwave-flash",
    "application/x-tar", "application/x-x509-ca-cert", "application/zip",
}
BINARY_CATEGORIES = {"audio", "font", "image", "model", "video"}


def category_of(mime):
    return mime.split("/", 1)[0] if "/" in mime else ""


def derive_is_text(mime):
    """True/False where determinable from the type alone, else None."""
    if not mime:
        return None
    low = mime.lower()
    if low.startswith("text/"):
        return True
    if low in TEXT_APPLICATION:
        return True
    if low.endswith("+json") or low.endswith("+xml"):
        return True
    if low in BINARY_APPLICATION:
        return False
    if category_of(low) in BINARY_CATEGORIES:
        return False
    return None


def _norm_ext(ext):
    ext = str(ext or "").lower()
    if ext and not ext.startswith("."):
        ext = "." + ext
    return ext


def make_row(extension, mime):
    mime = str(mime or "").strip()
    return {
        "extension": _norm_ext(extension),
        "type": mime,
        "category": category_of(mime),
        "is_text": derive_is_text(mime),
    }


def build_rows(mapping=None):
    """Rows from a {extension: type} mapping (default: known types).

    Default merges mimetypes.types_map and mimetypes.common_types,
    de-duplicated by (extension, type). A value may be one type or
    a list/tuple of types. Sorted by extension then type.
    """
    if mapping is None:
        merged = {}
        for table in (mimetypes.types_map, mimetypes.common_types):
            for ext, mime in table.items():
                merged.setdefault(_norm_ext(ext), set()).add(mime)
        mapping = {ext: sorted(types) for ext, types in merged.items()}
    rows = []
    for ext, value in mapping.items():
        values = value if isinstance(value, (list, tuple, set)) else [value]
        for mime in values:
            if mime:
                rows.append(make_row(ext, mime))
    rows.sort(key=lambda r: (r["extension"], r["type"].lower(), r["type"]))
    return rows


def _guessed_types(filename):
    """Guessed type strings for filename, across Python versions.

    guess_all_types (where present) returns (list_of_types,
    encoding). Newer versions removed it; guess_file_type and
    guess_type each return a single (type_or_None, encoding).
    Normalise all of these to a list of non-empty type strings.
    """
    guessed_all = getattr(mimetypes, "guess_all_types", None)
    if callable(guessed_all):
        guessed, _enc = guessed_all(filename)
        types = guessed if isinstance(guessed, (list, tuple, set)) else [guessed]
        return [t for t in types if t]
    for name in ("guess_file_type", "guess_type"):
        fn = getattr(mimetypes, name, None)
        if callable(fn):
            result = fn(filename)
            if isinstance(result, (list, tuple)):
                types = list(result[:1])
            else:
                types = [result]
            return [t for t in types if t]
    return []


def guess_rows(filename):
    """Rows for the guessed type(s) of filename (non-None types)."""
    guessed = _guessed_types(filename)
    ext = os.path.splitext(str(filename))[1].lower()
    rows = [make_row(ext, t) for t in guessed if t]
    rows.sort(key=lambda r: (r["extension"], r["type"].lower(), r["type"]))
    return rows


def filter_rows(rows, prefix=None, suffix=None, category=None, text_only=False):
    """AND of all given filters. prefix on type, suffix on extension."""
    out = []
    suf = _norm_ext(suffix) if suffix else None
    for r in rows:
        if prefix and not r["type"].lower().startswith(str(prefix).lower()):
            continue
        if suf and not r["extension"].startswith(suf):
            continue
        if category and r["category"].lower() != str(category).lower():
            continue
        if text_only and r["is_text"] is not True:
            continue
        out.append(r)
    return out


def render_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    for r in rows:
        v = "" if r["is_text"] is None else ("true" if r["is_text"] else "false")
        w.writerow([r["extension"], r["type"], r["category"], v])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "rows": [
        {"extension": r["extension"], "type": r["type"],
         "category": r["category"], "is_text": r["is_text"]} for r in rows]}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    opts = {"format": "csv", "prefix": None, "suffix": None,
            "category": None, "text_only": False, "guess": None,
            "output": None}
    value_flags = {"--format": "format", "--prefix": "prefix",
                   "--suffix": "suffix", "--category": "category",
                   "--guess": "guess", "--output": "output"}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--text-only" or a.startswith("--text-only="):
            if "=" in a:
                v = a.split("=", 1)[1].lower()
                if v not in ("true", "false", "1", "0", "yes", "no"):
                    return None
                opts["text_only"] = v in ("true", "1", "yes")
            else:
                opts["text_only"] = True
            i += 1
            continue
        matched = None
        for key in value_flags:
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
        if matched is None or value == "":
            return None
        opts[value_flags[matched]] = value
    if opts["format"] not in ("csv", "json"):
        return None
    return opts


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = _parse_args(argv)
    if opts is None:
        print(USAGE, file=sys.stderr)
        return 2
    rows = guess_rows(opts["guess"]) if opts["guess"] else build_rows()
    rows = filter_rows(rows, prefix=opts["prefix"], suffix=opts["suffix"],
                       category=opts["category"], text_only=opts["text_only"])
    text = render(rows, opts["format"])
    try:
        if opts["output"]:
            with open(opts["output"], "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        else:
            try:
                sys.stdout.reconfigure(encoding="utf-8")
            except Exception:
                pass
            sys.stdout.write(text)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
