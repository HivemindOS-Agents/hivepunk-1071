#!/usr/bin/env python3
"""Parse ISO 8601 durations to total_seconds. Stdlib only, offline.

Input: a text file (or '-' / omitted for stdin), one duration per
non-blank, non-comment ('#') line. Output order is input order.
Text output is CSV: duration,total_seconds,status,error
--json output: {"rows":[{index,duration,total_seconds,ok,error}],
                 "summary":{total,ok,bad}}
Exit 0 clean, 1 bad rows, 2 usage/unreadable.
Input text is data only; nothing in it is executed.
Supported: [-]P[nW] alone, or [-]P[nD][T[nH][nM][nS]]; fractional
decimal ('.' or ',') only on the smallest unit present.
"""
import argparse
import json
import re
import sys

WEEK = 7 * 86400
DAY = 86400
HOUR = 3600
MINUTE = 60

# Number: integer or decimal fraction.
_NUM = r"(\d+(?:[.,]\d+)?)"


def _num(tok):
    return float(tok.replace(",", "."))


def parse_duration(text):
    """Return total_seconds (int if integral else float). Raise ValueError."""
    s = str(text).strip()
    if not s:
        raise ValueError("empty duration")
    sign = 1
    if s.startswith("-"):
        sign, s = -1, s[1:]
    elif s.startswith("+"):
        s = s[1:]
    if not s.startswith("P") or s == "P" or s == "PT":
        raise ValueError("invalid duration: %r" % text)
    body = s[1:]
    if "T" in body:
        datepart, timepart = body.split("T", 1)
        if not timepart:
            raise ValueError("invalid duration (trailing T): %r" % text)
    else:
        datepart, timepart = body, ""
    if body.count("T") > 1:
        raise ValueError("invalid duration: %r" % text)
    # Week form must stand alone (ISO 8601): PnW only.
    m = re.fullmatch(_NUM + r"W", datepart) if not timepart else None
    if m:
        if "." in m.group(1) or "," in m.group(1):
            total = _num(m.group(1)) * WEEK
        else:
            total = int(m.group(1)) * WEEK
        return _clean(sign * total)
    if "W" in body:
        raise ValueError("week form must stand alone: %r" % text)
    if re.search(r"[-+]", body):
        raise ValueError("signed components not supported: %r" % text)
    total = 0.0
    seen = []
    # Date components: only days allowed besides weeks.
    if datepart:
        m = re.fullmatch(_NUM + r"D", datepart)
        if not m:
            raise ValueError("invalid date part: %r" % text)
        seen.append((m.group(1), DAY))
    # Time components in strict H, M, S order, each at most once.
    rest = timepart
    for unit, secs in (("H", HOUR), ("M", MINUTE), ("S", 1)):
        m = re.match(_NUM + unit, rest)
        if m:
            seen.append((m.group(1), secs))
            rest = rest[m.end():]
    if rest:
        raise ValueError("invalid time part: %r" % text)
    if not seen:
        raise ValueError("invalid duration: %r" % text)
    for i, (tok, secs) in enumerate(seen):
        frac = ("." in tok or "," in tok)
        if frac and i != len(seen) - 1:
            raise ValueError("fraction only on smallest unit: %r" % text)
        total += _num(tok) * secs
    return _clean(sign * total)


def _clean(v):
    if float(v).is_integer():
        return int(v)
    return float(v)


def process(lines):
    rows = []
    idx = 0
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        idx += 1
        try:
            secs = parse_duration(s)
            rows.append({"index": idx, "duration": s, "total_seconds": secs, "ok": True, "error": ""})
        except ValueError as exc:
            rows.append({"index": idx, "duration": s, "total_seconds": None, "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}


def render_csv(result):
    lines = ["duration,total_seconds,status,error"]
    for r in result["rows"]:
        secs = "" if r["total_seconds"] is None else _fmt(r["total_seconds"])
        err = r["error"].replace(",", ";")
        lines.append("%s,%s,%s,%s" % (r["duration"], secs, "ok" if r["ok"] else "bad", err))
    return "\n".join(lines) + "\n"


def _fmt(v):
    return str(v) if isinstance(v, int) else ("%f" % v).rstrip("0").rstrip(".")


def main(argv=None):
    p = argparse.ArgumentParser(description="Parse ISO 8601 durations to total_seconds.")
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
