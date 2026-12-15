#!/usr/bin/env python3
"""Parse ISO-8601 durations to total_seconds and normalized components.

Stdlib only, offline. Input text is data only; nothing in it is executed.

Input sources (in priority order):
  - one or more --text TEXT arguments (repeatable), else
  - a text file path, or '-' / omitted for stdin,
    one value per non-blank, non-comment ('#') line.
Input order is preserved.

Accepted form (uppercase only):
  [sign]P[n]W
  [sign]P[n]D[T[n]H[n]M[n]S]
  - sign: optional leading '-' (negative) or '+'.
    A sign anywhere else (e.g. 'P-1D', 'PT-1H', '--P1D') is bad.
  - weeks stand alone: 'P2W' is fine, 'P1W2D' is bad.
  - years and months are NOT accepted ('P1Y', 'P1M' are bad):
    their length in seconds is not fixed. 'M' after 'T' is minutes.
  - each value is digits with an optional fraction using '.' or ','
    ('PT0.5S', 'PT1,5S'); a fraction needs digits on both sides.
  - at least one component is required, and 'T' requires at least
    one time component: 'P', 'PT', 'P1DT' are bad.
  - components must be in W/D/H/M/S order and appear at most once.

Normalized form rebuilds the validated components canonically:
leading zeros dropped, ',' fraction separator becomes '.',
zero components dropped (an all-zero duration becomes 'PT0S'),
a leading '+' is dropped, a leading '-' is kept.
Components in the row are the values as given (not carried over,
so 'PT90M' has minutes=90; use total_seconds for the sum).
Bad rows: total_seconds is null (JSON) / empty (CSV), normalized
and components are empty/zeroed as documented in README, ok=false.
Text output is CSV:
  input,normalized,total_seconds,sign,weeks,days,hours,minutes,seconds,status,error
--json output: {"rows":[{index,input,normalized,total_seconds,sign,
  weeks,days,hours,minutes,seconds,ok,error}],
  "summary":{total,ok,bad},"clean":bool}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
"""
import argparse
import csv
import io
import json
import re
import sys
from decimal import Decimal

_NUM = r"[0-9]+(?:[.,][0-9]+)?"
_RE = re.compile(
    r"^(?P<sign>[+-])?P"
    r"(?:(?P<weeks>" + _NUM + r")W)?"
    r"(?:(?P<days>" + _NUM + r")D)?"
    r"(?P<time>T(?:(?P<hours>" + _NUM + r")H)?(?:(?P<minutes>" + _NUM + r")M)?(?:(?P<seconds>" + _NUM + r")S)?)?$"
)
_FIELDS = ("weeks", "days", "hours", "minutes", "seconds")
_SECONDS_PER = {"weeks": 7 * 86400, "days": 86400, "hours": 3600, "minutes": 60, "seconds": 1}
_KNOWN_OPTIONS = {"--text", "--json", "--help", "-h"}


def _num(text):
    """Decimal value, or None; ',' fraction separator accepted."""
    if text is None:
        return None
    return Decimal(text.replace(",", "."))


def _json_num(value):
    """Decimal -> int when integral, else float; None -> 0 for components."""
    if value is None:
        return 0
    if value == value.to_integral_value():
        return int(value)
    return float(value)


def _csv_num(value):
    return str(_json_num(value))


def _norm_component(value):
    """Canonical text for one component value (Decimal)."""
    if value == value.to_integral_value():
        return str(int(value))
    return format(value.normalize(), "f")


def parse_duration(text):
    """Return dict of structured fields for one input. Raise ValueError."""
    s = str(text).strip()
    if not s:
        raise ValueError("empty duration string")
    if any(ch.isspace() for ch in s):
        raise ValueError("invalid duration (whitespace): %r" % s)
    m = _RE.match(s)
    if not m:
        raise ValueError("invalid ISO-8601 duration: %r" % s)
    comps = {name: _num(m.group(name)) for name in _FIELDS}
    present = [name for name in _FIELDS if comps[name] is not None]
    if not present:
        raise ValueError("duration has no components: %r" % s)
    if m.group("time") is not None and not any(comps[n] is not None for n in ("hours", "minutes", "seconds")):
        raise ValueError("duration has 'T' but no time components: %r" % s)
    if comps["weeks"] is not None and len(present) > 1:
        raise ValueError("weeks must be the only component: %r" % s)
    sign = -1 if m.group("sign") == "-" else 1
    total = sum(comps[n] * _SECONDS_PER[n] for n in present) * sign
    prefix = "-" if sign < 0 else ""
    if comps["weeks"] is not None:
        normalized = "%sP%sW" % (prefix, _norm_component(comps["weeks"]))
    else:
        date_part = ""
        if comps["days"] is not None and comps["days"] != 0:
            date_part = "%sD" % _norm_component(comps["days"])
        time_bits = ""
        for name, suffix in (("hours", "H"), ("minutes", "M"), ("seconds", "S")):
            if comps[name] is not None and comps[name] != 0:
                time_bits += "%s%s" % (_norm_component(comps[name]), suffix)
        if not date_part and not time_bits:
            normalized = "%sPT0S" % prefix
        else:
            normalized = "%sP%s%s" % (prefix, date_part, ("T" + time_bits) if time_bits else "")
    out = {"normalized": normalized, "sign": sign,
           "total_seconds": _json_num(total)}
    for name in _FIELDS:
        out[name] = _json_num(comps[name]) if comps[name] is not None else 0
    return out


def process(values):
    """One row per non-blank input; a bad input becomes one bad row."""
    rows = []
    idx = 0
    for raw in values:
        s = str(raw).strip()
        if not s:
            continue
        idx += 1
        try:
            p = parse_duration(s)
            row = {"index": idx, "input": s, "ok": True, "error": ""}
            row.update(p)
            rows.append(row)
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "normalized": "",
                         "total_seconds": None, "sign": 0, "weeks": 0,
                         "days": 0, "hours": 0, "minutes": 0, "seconds": 0,
                         "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}


def process_lines(lines):
    """File/stdin variant: skip blanks and '#' comment lines."""
    kept = []
    for raw in lines:
        s = str(raw).strip()
        if not s or s.startswith("#"):
            continue
        kept.append(s)
    return process(kept)


def render_csv(result):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input", "normalized", "total_seconds", "sign", "weeks", "days", "hours", "minutes", "seconds", "status", "error"])
    for r in result["rows"]:
        total = "" if r["total_seconds"] is None else _csv_num(Decimal(str(r["total_seconds"])))
        w.writerow([r["input"], r["normalized"], total, str(r["sign"]),
                    _csv_num(Decimal(str(r["weeks"]))), _csv_num(Decimal(str(r["days"]))),
                    _csv_num(Decimal(str(r["hours"]))), _csv_num(Decimal(str(r["minutes"]))),
                    _csv_num(Decimal(str(r["seconds"]))),
                    "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()


def preprocess_argv(argv):
    """Rewrite '--text VALUE' to '--text=VALUE' before argparse.

    argparse treats a following token starting with '-' (e.g. the
    negative duration '-PT1H') as a new option and errors with
    'argument --text: expected one argument' (exit 2). Joining the
    pair with '=' makes argparse take the next token verbatim as
    the value, including values starting with '-' and the empty
    string ('--text='). A '--text' with no following token, or one
    followed by a known option (--json/--help/-h/--text or a
    '--text=...' token), is left untouched so argparse still
    reports it as a usage error (exit 2).
    """
    argv = [str(a) for a in argv]
    out = []
    i = 0
    while i < len(argv):
        tok = argv[i]
        if tok == "--text" and i + 1 < len(argv):
            nxt = argv[i + 1]
            if nxt not in _KNOWN_OPTIONS and not nxt.startswith("--text="):
                out.append("--text=" + nxt)
                i += 2
                continue
        out.append(tok)
        i += 1
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Parse ISO-8601 durations to total_seconds and normalized components.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--text", action="append", default=None, metavar="TEXT",
                   help="parse TEXT as a duration; repeatable, order preserved; takes priority over path; values starting with '-' (e.g. -PT1H) are accepted")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    raw = list(sys.argv[1:] if argv is None else argv)
    try:
        args = p.parse_args(preprocess_argv(raw))
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if args.text:
        result = process(args.text)
    else:
        try:
            if args.path == "-":
                text = sys.stdin.read()
            else:
                with open(args.path, encoding="utf-8") as fh:
                    text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (args.path, exc), file=sys.stderr)
            return 2
        result = process_lines(text.splitlines())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
