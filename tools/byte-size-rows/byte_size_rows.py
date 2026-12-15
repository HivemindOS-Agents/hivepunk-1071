#!/usr/bin/env python3
"""Parse/format human byte sizes to integer bytes. Stdlib only, offline.

Input: text file (or '-' / omitted for stdin), one size per
non-blank, non-comment ('#') line. Input order is preserved.
Text output is CSV: input,bytes,status,error
--json output: {"rows":[{index,input,bytes,ok,error}],
                 "summary":{total,ok,bad},"clean":bool}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
Input text is data only; nothing in it is executed.

Units (case-insensitive, optional space before unit):
  plain integer/decimal -> bytes
  B=1
  KiB/MiB/GiB/TiB/PiB/EiB = 1024-based
  KB/MB/GB/TB/PB/EB      = 1000-based (SI decimal)
Decimals use '.' only (e.g. 1.5 KiB = 1536). Results are
rounded to the nearest integer byte, halves rounded up.
Negative values, scientific notation, thousand separators
and unknown units are invalid.
"""
import argparse
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

UNITS = {
    "": 1,
    "b": 1,
    "kib": 1024,
    "mib": 1024 ** 2,
    "gib": 1024 ** 3,
    "tib": 1024 ** 4,
    "pib": 1024 ** 5,
    "eib": 1024 ** 6,
    "kb": 1000,
    "mb": 1000 ** 2,
    "gb": 1000 ** 3,
    "tb": 1000 ** 4,
    "pb": 1000 ** 5,
    "eb": 1000 ** 6,
}

_PATTERN = re.compile(r"^(\d+(?:\.\d+)?)\s*([A-Za-z]*)$")

_BINARY_FORMAT = [
    ("EiB", 1024 ** 6),
    ("PiB", 1024 ** 5),
    ("TiB", 1024 ** 4),
    ("GiB", 1024 ** 3),
    ("MiB", 1024 ** 2),
    ("KiB", 1024),
]


def parse_byte_size(text):
    """Return integer bytes for a human byte-size string. Raise ValueError."""
    s = str(text).strip()
    if not s:
        raise ValueError("empty byte size")
    if s.startswith("-"):
        raise ValueError("negative byte size: %r" % text)
    if s.startswith("+"):
        s = s[1:]
    m = _PATTERN.match(s)
    if not m:
        raise ValueError("invalid byte size: %r" % text)
    number, unit = m.group(1), m.group(2).lower()
    if unit not in UNITS:
        raise ValueError("unknown unit: %r" % text)
    value = Decimal(number) * Decimal(UNITS[unit])
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def format_byte_size(nbytes):
    """Format integer bytes using the largest exact-ish binary unit.

    Values below 1024 use B. Otherwise the largest KiB..EiB unit
    not exceeding the value is used, with up to 2 decimal places
    (trailing zeros stripped). Raise ValueError for negative or
    non-integer input.
    """
    if isinstance(nbytes, bool) or not isinstance(nbytes, int):
        raise ValueError("bytes must be an integer: %r" % (nbytes,))
    if nbytes < 0:
        raise ValueError("negative byte size: %r" % (nbytes,))
    if nbytes < 1024:
        return "%d B" % nbytes
    for name, size in _BINARY_FORMAT:
        if nbytes >= size:
            value = Decimal(nbytes) / Decimal(size)
            text = format(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")
            if "." in text:
                text = text.rstrip("0").rstrip(".")
            return "%s %s" % (text, name)
    return "%d B" % nbytes


def process(lines):
    rows = []
    idx = 0
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        idx += 1
        try:
            nbytes = parse_byte_size(s)
            rows.append({"index": idx, "input": s, "bytes": nbytes, "ok": True, "error": ""})
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "bytes": None, "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}


def render_csv(result):
    lines = ["input,bytes,status,error"]
    for r in result["rows"]:
        nbytes = "" if r["bytes"] is None else str(r["bytes"])
        err = r["error"].replace(",", ";")
        lines.append("%s,%s,%s,%s" % (r["input"], nbytes, "ok" if r["ok"] else "bad", err))
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="Parse human byte sizes to integer bytes.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    try:
        args = p.parse_args(list(sys.argv[1:] if argv is None else argv))
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    try:
        if args.path == "-":
            text = sys.stdin.read()
        else:
            with open(args.path, encoding="utf-8") as fh:
                text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        print("error: cannot read %s: %s" % (args.path, exc), file=sys.stderr)
        return 2
    result = process(text.splitlines())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
