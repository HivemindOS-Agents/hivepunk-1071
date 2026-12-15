#!/usr/bin/env python3
"""Parse UUID strings to canonical form, version, variant, raw hex.

Stdlib only, offline. Input is data only; nothing is executed.
Accepted (any hex case, outer whitespace stripped):
  hyphenated 8-4-4-4-12, 32 contiguous hex,
  braced {inner}, URN urn:uuid:inner (prefix case-insensitive).
  inner is hyphenated or 32-hex. Braces/URN never combined.
Validation is manual: after stripping optional braces (and the
URN prefix), the inner text must be exactly 32 hex digits or
8-4-4-4-12 hex groups, each digit checked as hex (via
int(...,16)). uuid.UUID is not used. E.g.
00000000-0000-4000-0x000-000000000000 is invalid (non-hex 'x'
in a 5-char group) and becomes a bad row, not a crash.
Canonical: lowercase hyphenated, derived from validated hex.
hex: 32 lowercase hex, no hyphens.
version: int of 13th hex digit (0-15 as written; not validated).
variant: from first hex digit of 4th group: 0-7 ncs, 8-b rfc4122,
  c-d microsoft, e-f future.
Bad rows: canonical/hex empty, version null (JSON)/empty (CSV),
variant empty, ok=false.
Text is CSV: input,canonical,hex,version,variant,status,error
JSON: {rows:[{index,input,canonical,hex,version,variant,ok,error}],
summary:{total,ok,bad},clean:bool}
Exit 0 clean, 1 bad rows, 2 usage/unreadable. Order preserved.
"""
import argparse, csv, io, json, sys

_HEXDIGITS = set("0123456789abcdefABCDEF")
_GROUP_LENGTHS = (8, 4, 4, 4, 12)
_VARIANTS = [(0x8, "ncs"), (0xC, "rfc4122"), (0xE, "microsoft"), (0x10, "future")]

def _variant(digit):
    v = int(digit, 16)
    for limit, name in _VARIANTS:
        if v < limit:
            return name
    return "future"

def _checked_hex(group):
    # Manual hex validation: every char a hex digit, and int(...,16) parses it.
    if not group or any(c not in _HEXDIGITS for c in group):
        raise ValueError("non-hex digit")
    int(group, 16)  # int(...,16) check on the validated digits
    return group.lower()

def _inner_to_hex32(inner, original):
    if "-" in inner:
        groups = inner.split("-")
        if tuple(len(g) for g in groups) != _GROUP_LENGTHS:
            raise ValueError("invalid UUID: %r" % original)
        try:
            return "".join(_checked_hex(g) for g in groups)
        except ValueError:
            raise ValueError("invalid UUID: %r" % original)
    if len(inner) != 32:
        raise ValueError("invalid UUID: %r" % original)
    try:
        return _checked_hex(inner)
    except ValueError:
        raise ValueError("invalid UUID: %r" % original)

def parse_uuid(text):
    s = str(text).strip()
    if not s:
        raise ValueError("empty UUID string")
    if any(c.isspace() for c in s):
        raise ValueError("invalid UUID (whitespace): %r" % s)
    inner = s
    low = s.lower()
    if low.startswith("urn:uuid:"):
        inner = s[9:]
        if not inner or "{" in inner or "}" in inner:
            raise ValueError("invalid URN UUID: %r" % s)
    elif s.startswith("{") or s.endswith("}"):
        if not (s.startswith("{") and s.endswith("}") and len(s) > 2):
            raise ValueError("invalid braced UUID: %r" % s)
        inner = s[1:-1]
        if not inner or "{" in inner or "}" in inner:
            raise ValueError("invalid braced UUID: %r" % s)
    hex32 = _inner_to_hex32(inner, s)
    canonical = "-".join((hex32[0:8], hex32[8:12], hex32[12:16], hex32[16:20], hex32[20:32]))
    return {"canonical": canonical, "hex": hex32, "version": int(hex32[12], 16), "variant": _variant(hex32[16])}

def process(values):
    rows, idx = [], 0
    for raw in values:
        s = str(raw).strip()
        if not s:
            continue
        idx += 1
        try:
            r = {"index": idx, "input": s, "ok": True, "error": ""}
            r.update(parse_uuid(s)); rows.append(r)
        except ValueError as exc:
            rows.append({"index": idx, "input": s, "canonical": "", "hex": "", "version": None, "variant": "", "ok": False, "error": str(exc)})
    bad = sum(1 for r in rows if not r["ok"])
    return {"rows": rows, "summary": {"total": len(rows), "ok": len(rows)-bad, "bad": bad}, "clean": bad == 0}

def process_lines(lines):
    kept = []
    for raw in lines:
        s = str(raw).strip()
        if s and not s.startswith("#"):
            kept.append(s)
    return process(kept)

def render_csv(result):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["input","canonical","hex","version","variant","status","error"])
    for r in result["rows"]:
        w.writerow([r["input"], r["canonical"], r["hex"], "" if r["version"] is None else str(r["version"]), r["variant"], "ok" if r["ok"] else "bad", r["error"]])
    return buf.getvalue()

def main(argv=None):
    p = argparse.ArgumentParser(description="Parse UUID strings to canonical form, version, variant and raw hex.")
    p.add_argument("path", nargs="?", default="-", help="input file, or '-' / omitted for stdin")
    p.add_argument("--text", action="append", default=None, metavar="TEXT", help="parse TEXT as a UUID; repeatable; takes priority over path")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text CSV")
    try:
        args = p.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if args.text:
        result = process(args.text)
    else:
        try:
            text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (args.path, exc), file=sys.stderr); return 2
        result = process_lines(text.splitlines())
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        sys.stdout.write(render_csv(result))
    return 0 if result["clean"] else 1

if __name__ == "__main__":
    sys.exit(main())
