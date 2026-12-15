#!/usr/bin/env python3
"""Parse timezone offset strings to canonical form and totals.

Stdlib only, offline. Input is data only; nothing is executed.
Accepted (outer whitespace stripped):
  Z / z, UTC, GMT (case-insensitive) -> zero offset
  [UTC|GMT] then Z, or a signed numeric offset
  signed numeric: sign (required) + HH:MM, HHMM, HH, or H:MM
  optional UTC/GMT prefix (case-insensitive) before Z or numeric
Range: magnitude at most 14:00; minutes/seconds fields < 60.
Seconds form (+HH:MM:SS) is not accepted.
Canonical: always signed, two-digit hours, e.g. +05:30, -08:00,
+00:00 for Z/UTC/GMT/zero.
Bad rows: canonical empty, totals null (JSON)/empty (CSV),
sign 0, hours/minutes 0, ok=false.
Text CSV: input,canonical,total_seconds,total_minutes,sign,hours,minutes,status,error
JSON: {rows:[{index,input,canonical,total_seconds,total_minutes,
sign,hours,minutes,ok,error}],summary:{total,ok,bad},clean:bool}
Exit 0 clean, 1 bad rows, 2 usage/unreadable. Order preserved.
"""
import argparse, csv, io, json, re, sys

_PREFIX = re.compile(r"^(?:utc|gmt)", re.IGNORECASE)
_NUM = re.compile(r"^([+-])(?:([0-9]{1,2}):([0-9]{2})|([0-9]{2})([0-9]{2})|([0-9]{1,2}))$")
_KNOWN_OPTIONS = {"--text", "--json", "--help", "-h"}
_MAX_MINUTES = 14 * 60

def parse_tz_offset(text):
    s = str(text).strip()
    if not s:
        raise ValueError("empty timezone offset")
    if any(c.isspace() for c in s):
        raise ValueError("invalid timezone offset (whitespace): %r" % s)
    body = s
    m = _PREFIX.match(body)
    if m:
        body = body[m.end():]
        if not body:
            return _result(0, 0, 0)
    if body in ("Z", "z"):
        return _result(0, 0, 0)
    m = _NUM.match(body)
    if not m:
        raise ValueError("invalid timezone offset: %r" % s)
    sign_char = m.group(1)
    if m.group(2) is not None:
        hours, minutes = int(m.group(2)), int(m.group(3))
    elif m.group(4) is not None:
        hours, minutes = int(m.group(4)), int(m.group(5))
    else:
        hours, minutes = int(m.group(6)), 0
    if minutes > 59:
        raise ValueError("invalid timezone offset (minutes): %r" % s)
    total = hours * 60 + minutes
    if total > _MAX_MINUTES:
        raise ValueError("timezone offset out of range: %r" % s)
    if sign_char == "-":
        total = -total
    return _result(total, hours, minutes)

def _result(total_minutes, hours, minutes):
    sign = (total_minutes > 0) - (total_minutes < 0)
    canonical = "%s%02d:%02d" % ("-" if total_minutes < 0 else "+", hours, minutes)
    return {"canonical": canonical, "total_seconds": total_minutes * 60,
            "total_minutes": total_minutes, "sign": sign,
            "hours": hours, "minutes": minutes}

# Aliases for callers using other natural names.
parse_timezone_offset = parse_tz_offset
parse_offset = parse_tz_offset

def process(values):
    rows, idx = [], 0
    for raw in values:
        s = str(raw).strip()
        if not s:
            continue
        idx += 1
        try:
            r = {"index": idx, "input": s, "ok": True, "error": ""}
            r.update(parse_tz_offset(s))
            rows.append(r)
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "canonical": "",
                         "total_seconds": None, "total_minutes": None,
                         "sign": 0, "hours": 0, "minutes": 0,
                         "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows) - bad, "bad": bad}, "clean": bad == 0}

def process_lines(lines):
    kept = []
    for raw in lines:
        s = str(raw).strip()
        if s and not s.startswith("#"):
            kept.append(s)
    return process(kept)

def render_csv(result):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input", "canonical", "total_seconds", "total_minutes", "sign", "hours", "minutes", "status", "error"])
    for r in result["rows"]:
        w.writerow([r["input"], r["canonical"],
                    "" if r["total_seconds"] is None else str(r["total_seconds"]),
                    "" if r["total_minutes"] is None else str(r["total_minutes"]),
                    str(r["sign"]), str(r["hours"]), str(r["minutes"]),
                    "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()

def preprocess_argv(argv):
    """Rewrite '--text VALUE' to '--text=VALUE' before argparse.

    Lets values starting with '-' (e.g. -05:00) reach --text;
    a bare --text or one followed by a known option stays a
    usage error (exit 2).
    """
    argv = [str(a) for a in argv]
    out, i = [], 0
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
    p = argparse.ArgumentParser(description="Parse timezone offset strings to canonical form and totals.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--text", action="append", default=None, metavar="TEXT", help="parse TEXT as a timezone offset; repeatable; takes priority over path")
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
            text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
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
