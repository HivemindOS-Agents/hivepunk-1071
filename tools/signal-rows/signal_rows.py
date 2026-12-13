#!/usr/bin/env python3
"""List POSIX signals as rows.

Stdlib-only, offline. Each row is exactly:
  {"number": int, "name": str, "is_valid_signal": bool}
Rows sorted by (number, name). Source defaults to signal.Signals;
callers/tests may inject `members` (mapping, pairs, dicts, int or
enum-like objects with .name/.value) and `valid` (numbers, names,
enum-like objects, mapping, callable, or iterable thereof).
Filters prefix/min_num/max_num are AND-combined, min/max inclusive.
CSV header: number,name,is_valid_signal (true/false cells).
JSON: {"count": N, "signals": [rows...]}.
Exit 0 on success, 2 on usage/output errors.
"""
import csv
import io
import json
import signal
import sys

USAGE = ("usage: signal_rows.py [--format csv|json] [--prefix P] "
         "[--min-num N] [--max-num N] [--output PATH]")
FIELDS = ["number", "name", "is_valid_signal"]


def _as_int(v):
    """Coerce int / enum-like (.value) / numeric string to int."""
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, int):
        return v
    val = getattr(v, "value", None)
    if val is not None and not isinstance(val, str):
        try:
            return int(val)
        except Exception:
            pass
    return int(v)


def _as_name(v):
    if isinstance(v, str):
        return v
    n = getattr(v, "name", None)
    if isinstance(n, str):
        return n
    return str(v)


def derive(number, name=None, is_valid_signal=False, **kw):
    """derive(9, 'SIGKILL') / derive(9, 'SIGKILL', True).

    Also tolerates derive('SIGKILL', 9) and keyword forms.
    """
    if "valid" in kw:
        is_valid_signal = kw.pop("valid")
    if "is_valid" in kw:
        is_valid_signal = kw.pop("is_valid")
    if name is None:
        name = kw.get("name", "")
        number = kw.get("number", kw.get("num", number))
    # Swapped form: first arg is a name string, second is numeric
    if isinstance(number, str) and not isinstance(name, str):
        number, name = name, number
    elif isinstance(number, str) and isinstance(name, (int,)):
        number, name = name, number
    return {"number": _as_int(number), "name": str(name),
            "is_valid_signal": bool(is_valid_signal)}


def _valid_sets(valid):
    nums, names = set(), set()
    if valid is None:
        return nums, names
    if isinstance(valid, bool):
        return nums, names
    if isinstance(valid, dict):
        # mapping name->number/bool or number->name
        items = list(valid.items())
    elif isinstance(valid, (str, int)) or hasattr(valid, "value"):
        items = [(valid, None)]
    else:
        try:
            items = [(v, None) for v in valid]
        except TypeError:
            items = [(valid, None)]
    def add(v):
        if isinstance(v, bool):
            return
        if isinstance(v, str):
            names.add(v)
            try:
                nums.add(int(v))
            except Exception:
                pass
            return
        n = getattr(v, "name", None)
        if isinstance(n, str):
            names.add(n)
        try:
            nums.add(_as_int(v))
        except Exception:
            pass
    for k, v in items:
        add(k)
        if v is not None and not isinstance(v, bool):
            add(v)
        elif isinstance(k, dict):
            pass
    return nums, names


def _real_valid():
    try:
        fn = getattr(signal, "valid_signals", None)
        if callable(fn):
            return _valid_sets(fn())
    except Exception:
        pass
    return set(), set()


def _coerce(entry):
    """Return (name, number, explicit_valid_or_None) or None."""
    if isinstance(entry, dict):
        name = entry.get("name") or entry.get("signal")
        num = None
        for k in ("number", "num", "signum", "value", "no"):
            if k in entry:
                num = entry[k]
                break
        if name is None and num is not None:
            try:
                name = signal.Signals(_as_int(num)).name
            except Exception:
                name = str(num)
        if name is None or num is None:
            return None
        ev = None
        for k in ("is_valid_signal", "is_valid", "valid"):
            if k in entry:
                ev = bool(entry[k])
                break
        return str(name), _as_int(num), ev
    if isinstance(entry, (list, tuple)):
        if len(entry) < 2:
            return _coerce(entry[0]) if entry else None
        a, b = entry[0], entry[1]
        ev = bool(entry[2]) if len(entry) >= 3 and isinstance(entry[2], bool) else None
        if isinstance(a, str) and not isinstance(b, str):
            return a, _as_int(b), ev
        if isinstance(b, str):
            return b, _as_int(a), ev
        return _coerce(a) if _coerce(a) else _coerce(b)
    if isinstance(entry, bool):
        return None
    if isinstance(entry, int):
        try:
            m = signal.Signals(entry)
            return m.name, int(m.value), None
        except Exception:
            return str(entry), int(entry), None
    # enum-like / Signals / FakeSig
    name = getattr(entry, "name", None)
    val = getattr(entry, "value", None)
    if val is None:
        val = getattr(entry, "number", getattr(entry, "num", None))
    if isinstance(name, str) and val is not None:
        return name, _as_int(val), None
    return None


def build_rows(members=None, valid=None, prefix=None, min_num=None,
               max_num=None, **kw):
    # Aliases
    if members is None:
        for k in ("entries", "data", "signals", "rows"):
            if k in kw:
                members = kw.pop(k)
                break
    if prefix is None:
        prefix = kw.get("name_prefix")
    if min_num is None:
        for k in ("min_number", "minimum", "min"):
            if k in kw:
                min_num = kw[k]
                break
    if max_num is None:
        for k in ("max_number", "maximum", "max"):
            if k in kw:
                max_num = kw[k]
                break
    is_real = members is None
    if is_real:
        members = list(signal.Signals)
    if valid is None and is_real:
        vnums, vnames = _real_valid()
    elif callable(valid):
        vnums, vnames = set(), set()
        valid_callable = valid
        valid = None
    else:
        valid_callable = None
        vnums, vnames = _valid_sets(valid)
    pairs = []
    if isinstance(members, dict):
        iterable = []
        for k, v in members.items():
            if isinstance(v, dict):
                d = dict(v)
                d.setdefault("name", k)
                iterable.append(d)
            else:
                iterable.append((k, v))
    else:
        try:
            iterable = list(members)
        except TypeError:
            iterable = [members]
    for entry in iterable:
        c = _coerce(entry)
        if c is None:
            continue
        name, num, ev = c
        if ev is not None:
            ok = ev
        elif valid_callable is not None:
            try:
                ok = bool(valid_callable(num)) or bool(valid_callable(name))
            except Exception:
                ok = False
        else:
            ok = (num in vnums) or (name in vnames)
        pairs.append({"number": num, "name": name, "is_valid_signal": bool(ok)})
    pairs.sort(key=lambda r: (r["number"], r["name"]))
    out = pairs
    if prefix is not None:
        out = [r for r in out if r["name"].startswith(str(prefix))]
    if min_num is not None:
        mn = _as_int(min_num)
        out = [r for r in out if r["number"] >= mn]
    if max_num is not None:
        mx = _as_int(max_num)
        out = [r for r in out if r["number"] <= mx]
    return out


def filter_rows(rows, prefix=None, min_num=None, max_num=None, **kw):
    if min_num is None:
        min_num = kw.get("min_number")
    out = []
    for r in rows:
        c = _coerce(r)
        if c is None:
            continue
        name, num, ev = c
        if prefix is not None and not name.startswith(str(prefix)):
            continue
        if min_num is not None and num < _as_int(min_num):
            continue
        if max_num is not None and num > _as_int(max_num):
            continue
        out.append({"number": num, "name": name,
                    "is_valid_signal": bool(ev) if ev is not None else False})
    out.sort(key=lambda r: (r["number"], r["name"]))
    return out


def signal_names():
    return [m.name for m in signal.Signals]


def valid_signals():
    return build_rows()


def _norm_row(r):
    c = _coerce(r)
    if c is not None:
        name, num, ev = c
        ok = bool(ev) if ev is not None else False
        return {"number": num, "name": name, "is_valid_signal": ok}
    return {"number": r.get("number"), "name": r.get("name"),
            "is_valid_signal": bool(r.get("is_valid_signal", False))}


def render_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    for r in rows:
        n = _norm_row(r)
        w.writerow([n["number"], n["name"],
                    "true" if n["is_valid_signal"] else "false"])
    return buf.getvalue()


def render_json(rows):
    sigs = [_norm_row(r) for r in rows]
    payload = {"count": len(sigs), "signals": sigs}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    opts = {"format": "csv", "prefix": None, "min_num": None,
            "max_num": None, "output": None}
    value_flags = {"--format": "format", "--prefix": "prefix",
                   "--min-num": "min_num", "--min_num": "min_num",
                   "--max-num": "max_num", "--output": "output"}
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
    for k in ("min_num", "max_num"):
        if opts[k] is not None:
            try:
                if opts[k].strip() != str(int(opts[k].strip())) and "." in opts[k]:
                    return None
                opts[k] = int(opts[k])
            except Exception:
                return None
    return opts


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = _parse_args(argv)
    if opts is None:
        print(USAGE, file=sys.stderr)
        return 2
    rows = build_rows(prefix=opts["prefix"], min_num=opts["min_num"],
                      max_num=opts["max_num"])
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
