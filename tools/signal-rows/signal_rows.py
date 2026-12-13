#!/usr/bin/env python3
"""List POSIX signal names/numbers as rows, sorted by num then name.

Stdlib-only, offline. Source is the stdlib signal.Signals enum
(or caller-supplied fake entries for tests). Each row:
  name  e.g. "SIGTERM"
  num   e.g. 15  (aliases number/signum/value also readable)

Filters (AND-combined): --prefix P (name startswith P),
--min-num N (num >= N, inclusive), --max-num N (num <= N).

Exit 0 on success, 2 on usage/output errors.
"""
import csv
import io
import json
import signal
import sys

USAGE = ("usage: signal_rows.py [--format csv|json] [--prefix P] "
         "[--min-num N] [--max-num N] [--output PATH]")
FIELDS = ["name", "num"]
_ALIASES = {"number": "num", "signum": "num", "value": "num",
            "signal": "name", "signame": "name"}


class Row(dict):
    """dict with canonical keys name/num; alias keys readable."""
    def __getitem__(self, key):
        return super().__getitem__(_ALIASES.get(key, key))
    def get(self, key, default=None):
        return super().get(_ALIASES.get(key, key), default)
    def __contains__(self, key):
        return super().__contains__(_ALIASES.get(key, key))


def _row_num(r):
    try:
        return int(r.get("num", r.get("number", r.get("signum"))))
    except (TypeError, ValueError, AttributeError):
        return None


def _row_name(r):
    try:
        return str(r.get("name", r.get("signal", "")))
    except AttributeError:
        return ""


def make_row(name, num):
    return Row({"name": str(name), "num": int(num)})


def _coerce_entry(entry):
    """Return (name, num) or None for dict/tuple/int fake entries."""
    if isinstance(entry, dict):
        name = entry.get("name") or entry.get("signal") or entry.get("signame")
        num = entry.get("num")
        if num is None:
            num = entry.get("number", entry.get("signum", entry.get("value")))
        if name is not None and num is not None:
            return str(name), int(num)
        return None
    if isinstance(entry, (list, tuple)) and len(entry) >= 2:
        a, b = entry[0], entry[1]
        # (name, num) preferred; accept (num, name) too.
        try:
            return str(a), int(b)
        except (TypeError, ValueError):
            return str(b), int(a)
    if isinstance(entry, int):
        try:
            return signal.Signals(entry).name, int(entry)
        except ValueError:
            return "SIG%d" % entry, int(entry)
    return None


def build_rows(entries=None):
    """Rows sorted by num then name.

    entries=None: all signal.Signals members.
    Otherwise a mapping {name: num}, or an iterable of
    (name, num) tuples / dicts / ints (fake entries).
    """
    pairs = []
    if entries is None:
        for member in signal.Signals:
            pairs.append((member.name, int(member)))
    elif isinstance(entries, dict):
        for name, value in entries.items():
            coerced = _coerce_entry(value) if isinstance(value, dict) else None
            if coerced is not None:
                pairs.append(coerced)
            else:
                pairs.append((str(name), int(value)))
    else:
        for entry in entries:
            coerced = _coerce_entry(entry)
            if coerced is not None:
                pairs.append(coerced)
    rows = [make_row(name, num) for name, num in pairs]
    rows.sort(key=lambda r: (r["num"], r["name"]))
    return rows


def filter_rows(rows, prefix=None, min_num=None, max_num=None, **kw):
    """AND of all given filters. min_num/max_num are inclusive."""
    if min_num is None:
        min_num = kw.get("min_number", kw.get("min", kw.get("minimum")))
    if max_num is None:
        max_num = kw.get("max_number", kw.get("max", kw.get("maximum")))
    if prefix is None:
        prefix = kw.get("name_prefix")
    out = []
    for r in rows:
        name = _row_name(r)
        num = _row_num(r)
        if prefix and not name.startswith(str(prefix)):
            continue
        if min_num is not None and (num is None or num < int(min_num)):
            continue
        if max_num is not None and (num is None or num > int(max_num)):
            continue
        out.append(r)
    return out


def render_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    for r in rows:
        w.writerow([_row_name(r), _row_num(r)])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "rows": [
        {"name": _row_name(r), "num": _row_num(r)} for r in rows]}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    opts = {"format": "csv", "prefix": None, "min_num": None,
            "max_num": None, "output": None}
    value_flags = {"--format": "format", "--prefix": "prefix",
                   "--min-num": "min_num", "--min_num": "min_num",
                   "--max-num": "max_num", "--max_num": "max_num",
                   "--output": "output"}
    i = 0
    while i < len(argv):
        a = argv[i]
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
    for key in ("min_num", "max_num"):
        if opts[key] is not None:
            try:
                opts[key] = int(opts[key])
            except ValueError:
                return None
    return opts


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = _parse_args(argv)
    if opts is None:
        print(USAGE, file=sys.stderr)
        return 2
    rows = filter_rows(build_rows(), prefix=opts["prefix"],
                       min_num=opts["min_num"], max_num=opts["max_num"])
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
