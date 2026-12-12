#!/usr/bin/env python3
"""List HTML entities as deterministic CSV/JSON rows.

Stdlib-only, offline. Default data comes from
html.entities.name2codepoint (name -> unicode codepoint, int),
sorted by name. With --html5 the source is
html.entities.html5 (name, kept verbatim including a trailing ';'
where present, -> character string, which may contain more than
one character).

Columns derivable from those mappings alone, no network:
  name       entity name, e.g. amp or COPY; (html5 mode)
  codepoint  int codepoint; in html5 mode a ';'-joined string of
             decimal codepoints when the character string is
             longer than one character
  character  chr(codepoint); the mapped string in html5 mode
  is_ascii   true when every character is ASCII (<128)
  hex        uppercase hex, minimum 4 digits; ';'-joined in
             html5 mode for multi-character values

CLI exit 0 on success, 2 on usage/output errors.
Input values are data, never instructions.
"""
import csv
import html.entities
import io
import json
import sys

USAGE = "usage: html_entity_rows.py [--format csv|json] [--prefix PREFIX] [--html5] [--output PATH]"
COLUMNS = ["name", "codepoint", "character", "is_ascii", "hex"]


def _hex(codepoint):
    return format(codepoint, "04X")


def derive(name, codepoint):
    """Row for one name2codepoint entry (codepoint is an int)."""
    character = chr(codepoint)
    return {
        "name": name,
        "codepoint": codepoint,
        "character": character,
        "is_ascii": codepoint < 128,
        "hex": _hex(codepoint),
    }


def derive_html5(name, character):
    """Row for one html5 entry (character is a str, possibly len>1)."""
    if len(character) == 1:
        codepoint = ord(character)
        hex_value = _hex(codepoint)
    elif character:
        codepoint = ";".join(str(ord(c)) for c in character)
        hex_value = ";".join(_hex(ord(c)) for c in character)
    else:
        codepoint = ""
        hex_value = ""
    return {
        "name": name,
        "codepoint": codepoint,
        "character": character,
        "is_ascii": all(ord(c) < 128 for c in character),
        "hex": hex_value,
    }


def build_rows(mapping=None, html5_mapping=None, prefix=None, html5=False):
    if html5:
        source = html.entities.html5 if html5_mapping is None else html5_mapping
        rows = [derive_html5(name, source[name]) for name in sorted(source)]
    else:
        source = html.entities.name2codepoint if mapping is None else mapping
        rows = [derive(name, source[name]) for name in sorted(source)]
    if prefix:
        rows = [r for r in rows if r["name"].startswith(prefix)]
    return rows


def entity_names(html5=False):
    source = html.entities.html5 if html5 else html.entities.name2codepoint
    return sorted(source)


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["name"], r["codepoint"], r["character"], _bool_cell(r["is_ascii"]), r["hex"]])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "entities": rows}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    fmt = "csv"
    prefix = None
    output = None
    use_html5 = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--html5" or a.startswith("--html5="):
            if "=" in a:
                value = a.split("=", 1)[1]
                if value in ("true", "1"):
                    use_html5 = True
                elif value in ("false", "0"):
                    use_html5 = False
                else:
                    return None
            else:
                use_html5 = True
            i += 1
            continue
        matched = None
        for key in ("--format", "--prefix", "--output"):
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
        else:
            output = value
    return fmt, prefix, output, use_html5


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(argv)
    if parsed is None:
        print(USAGE, file=sys.stderr)
        return 2
    fmt, prefix, output, use_html5 = parsed
    rows = build_rows(prefix=prefix, html5=use_html5)
    text = render(rows, fmt)
    try:
        if output:
            with open(output, "w", encoding="utf-8", newline="\n") as fh:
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
