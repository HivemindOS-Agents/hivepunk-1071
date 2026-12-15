#!/usr/bin/env python3
"""Convert epoch seconds/milliseconds and ISO8601 UTC to/from epoch seconds.

Stdlib only, offline. Input text is data only; nothing in it
is executed. Input order is preserved.

Input: text file (or '-' / omitted for stdin), one value per
non-blank, non-comment ('#') line.

Accepted values:
  - ISO8601 UTC: YYYY-MM-DDTHH:MM:SS[.fraction](Z|+00:00|+0000|+00)
    (separator may be 'T' or a single space; fractional seconds
    are truncated toward zero; only zero UTC offsets are accepted,
    so a naive datetime or a non-zero offset is invalid)
  - Numeric seconds (default, --unit seconds): an integer or
    decimal float, e.g. 1700000000, 1700000000.9, -1
  - Numeric milliseconds (--unit milliseconds): an integer or
    decimal float, e.g. 1700000000123, divided by 1000 and
    truncated toward zero to integer seconds
  - --unit iso: only ISO8601 UTC values are accepted
  - --unit auto (default): ISO8601 UTC if it looks ISO, else
    numeric seconds (milliseconds only via --unit milliseconds)

Output row for every valid value carries both directions:
integer epoch_seconds and its ISO8601 UTC form ...Z.
Text output is CSV: input,epoch_seconds,iso_utc,status,error
--json output: {"rows":[{index,input,epoch_seconds,iso_utc,ok,error}],
                 "summary":{total,ok,bad},"clean":bool}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_DOWN

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

_NUM_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")
_ISO_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})[T ]"
    r"(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?"
    r"(Z|[+-]00:00|[+-]0000|[+-]00)$"
)


def format_iso(epoch_seconds):
    """Return ISO8601 UTC 'YYYY-MM-DDTHH:MM:SSZ' for integer seconds."""
    if isinstance(epoch_seconds, bool) or not isinstance(epoch_seconds, int):
        raise ValueError("epoch seconds must be an integer: %r" % (epoch_seconds,))
    try:
        dt = EPOCH + timedelta(seconds=epoch_seconds)
    except OverflowError:
        raise ValueError("epoch seconds out of range: %r" % (epoch_seconds,))
    return "%04d-%02d-%02dT%02d:%02d:%02dZ" % (
        dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)


def parse_iso8601_utc(text):
    """Return integer epoch seconds for an ISO8601 UTC string."""
    s = str(text).strip()
    m = _ISO_RE.match(s)
    if not m:
        raise ValueError("invalid ISO8601 UTC timestamp: %r" % text)
    year, mon, day, hh, mm, ss = (int(g) for g in m.groups()[:6])
    try:
        dt = datetime(year, mon, day, hh, mm, ss, tzinfo=timezone.utc)
    except ValueError as exc:
        raise ValueError("invalid ISO8601 UTC timestamp %r: %s" % (text, exc))
    delta = dt - EPOCH
    # timedelta normalises negatives into days + positive seconds.
    return delta.days * 86400 + delta.seconds


def parse_epoch_seconds(text, unit="auto"):
    """Return integer epoch seconds for one value. Raise ValueError.

    unit: 'auto' (ISO or numeric seconds), 'seconds',
    'milliseconds', or 'iso'.
    """
    if unit not in ("auto", "seconds", "milliseconds", "iso"):
        raise ValueError("unknown unit: %r" % (unit,))
    s = str(text).strip()
    if not s:
        raise ValueError("empty epoch value")
    # ISO detection: contains a date separator or ends with Z.
    if unit == "iso" or (unit in ("auto", "seconds", "milliseconds")
                         and ("-" in s[1:] and "T" in s.upper() or s.endswith("Z"))):
        # Seconds/milliseconds modes still accept ISO input; the
        # numeric interpretation only applies to plain numbers.
        if "-" in s or "T" in s.upper() or s.endswith("Z"):
            # Only try ISO if it is not a plain (possibly negative) number.
            if not _NUM_RE.match(s):
                return parse_iso8601_utc(s)
    if unit == "iso":
        raise ValueError("invalid ISO8601 UTC timestamp: %r" % text)
    if not _NUM_RE.match(s):
        raise ValueError("invalid epoch value: %r" % text)
    try:
        value = Decimal(s)
    except InvalidOperation:
        raise ValueError("invalid epoch value: %r" % text)
    if unit == "milliseconds":
        value = value / Decimal(1000)
    # Truncate toward zero (ROUND_DOWN in decimal = toward zero).
    return int(value.to_integral_value(rounding=ROUND_DOWN))


def process(lines, unit="auto"):
    rows = []
    idx = 0
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        idx += 1
        try:
            secs = parse_epoch_seconds(s, unit=unit)
            iso = format_iso(secs)
            rows.append({"index": idx, "input": s, "epoch_seconds": secs,
                         "iso_utc": iso, "ok": True, "error": ""})
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "epoch_seconds": None,
                         "iso_utc": "", "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows,
            "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad},
            "clean": bad == 0}


def render_csv(result):
    lines = ["input,epoch_seconds,iso_utc,status,error"]
    for r in result["rows"]:
        secs = "" if r["epoch_seconds"] is None else str(r["epoch_seconds"])
        err = r["error"].replace(",", ";")
        lines.append("%s,%s,%s,%s,%s" % (r["input"], secs, r["iso_utc"],
                                       "ok" if r["ok"] else "bad", err))
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Convert epoch seconds/milliseconds and ISO8601 UTC to integer epoch seconds.")
    p.add_argument("path", nargs="?", default="-",
                   help="input file, or '-' / omitted for stdin")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    p.add_argument("--unit", choices=["auto", "seconds", "milliseconds", "iso"],
                   default="auto",
                   help="numeric unit: auto=seconds (default), seconds, milliseconds, or iso-only")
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
    result = process(text.splitlines(), unit=args.unit)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
