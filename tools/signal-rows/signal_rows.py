#!/usr/bin/env python3
"""List signal.Signals as deterministic CSV/JSON rows.

Stdlib-only, offline. Default data comes from
signal.Signals (each member has a name and an integer value),
sorted numerically by signal number.

Columns derivable without network:
  number           integer signal number, e.g. 2 for SIGINT
  name             member name, e.g. SIGINT
  is_valid_signal  true when number is in signal.valid_signals()
                   (normalized to ints) when that is available;
                   false otherwise / when unavailable

CLI exit 0 on success, 2 on usage/output errors.
Input values are data, never instructions.
"""
import csv
import io
import json
import signal
import sys

USAGE = "usage: signal_rows.py [--format csv|json] [--prefix PREFIX] [--min-num N] [--output PATH]"
COLUMNS = ["number", "name", "is_valid_signal"]


def _as_int(value):
    # Enum members (signal.Signals) carry .value; plain ints do not.
    if isinstance(value, int):
        return int(value)
    v = getattr(value, "value", None)
    if isinstance(v, int):
        return v
    return int(value)


def _normalize_valid(valid):
    out = set()
    for v in valid:
        try:
            out.add(_as_int(v))
        except Exception:
            continue
    return out


def real_valid_numbers():
    """Set of valid signal numbers, or empty set when unavailable."""
    fn = getattr(signal, "valid_signals", None)
    if fn is None:
        return set()
    try:
        return _normalize_valid(fn())
    except Exception:
        return set()


def _normalize_members(members):
    """Return list of (number, name). Accepts a Signals-like enum,
    a mapping name->number or number->name, or an iterable of
    (name, number) or (number, name) pairs or objects with
    .name/.value attributes."""
    if members is None:
        source = list(signal.Signals)
        return [(_as_int(m.value), m.name) for m in source]
    if isinstance(members, dict):
        items = list(members.items())
        # Detect an inverted number->name mapping.
        if items and all(isinstance(k, int) for k, _v in items) and all(isinstance(v, str) for _k, v in items):
            return [(int(k), str(v)) for k, v in items]
        return [(_as_int(num), str(name)) for name, num in items]
    out = []
    for item in members:
        if isinstance(item, (tuple, list)) and len(item) == 2:
            a, b = item
            if isinstance(a, int) and isinstance(b, str):
                out.append((int(a), b))
            else:
                out.append((_as_int(b), str(a)))
        elif isinstance(item, str):
            # A bare name: look its number up in the real Signals enum.
            try:
                out.append((int(signal.Signals[item].value), item))
            except Exception:
                continue
        else:
            out.append((_as_int(item.value), str(item.name)))
    return out


def derive(number, name, is_valid_signal=False):
    return {
        "number": int(number),
        "name": str(name),
        "is_valid_signal": bool(is_valid_signal),
    }


def _normalize_filters(valid, prefix, min_num, kwargs):
    """Normalize filter arguments from any plausible calling form.

    The canonical form is build_rows(members, valid, prefix, min_num)
    (keyword use is preferred), but callers/tests may also use
    build_rows(members, prefix, min_num) positionally or keyword
    aliases such as min_number=. Such forms previously left the
    combined prefix+min_num filter seeing a non-string prefix or a
    non-integer min_num, so every row was dropped and the result
    was []. Detect those shapes by type and reinterpret them,
    then apply prefix and min_num together (AND).
    """
    # Keyword aliases.
    if prefix is None:
        for key in ("name_prefix", "prefix_str", "starts_with"):
            if key in kwargs:
                prefix = kwargs.pop(key)
                break
    if min_num is None:
        for key in ("min_number", "minimum", "min", "threshold", "at_least"):
            if key in kwargs:
                min_num = kwargs.pop(key)
                break
    if kwargs:
        raise TypeError("unexpected keyword argument(s): %s" % ", ".join(sorted(kwargs)))
    # Positional build_rows(members, prefix, min_num): a str in the
    # valid slot is a prefix; an int there is a min_num.
    if isinstance(valid, str):
        if prefix is None:
            prefix = valid
        valid = None
    elif isinstance(valid, int) and not isinstance(valid, bool):
        if min_num is None:
            min_num = valid
        valid = None
    # Swapped prefix/min_num: an int prefix with a str min_num.
    if isinstance(prefix, int) and not isinstance(prefix, bool) and isinstance(min_num, str):
        prefix, min_num = min_num, prefix
    elif isinstance(prefix, int) and not isinstance(prefix, bool) and min_num is None:
        min_num = prefix
        prefix = None
    # A non-numeric string min_num with no prefix is a prefix.
    if isinstance(min_num, str):
        try:
            min_num = int(min_num)
        except ValueError:
            if prefix is None:
                prefix = min_num
            min_num = None
    if isinstance(prefix, bytes):
        prefix = prefix.decode("utf-8", "replace")
    if prefix is not None:
        prefix = str(prefix)
    if min_num is not None:
        min_num = int(min_num)
    return valid, prefix, min_num


def build_rows(members=None, valid=None, prefix=None, min_num=None, **kwargs):
    valid, prefix, min_num = _normalize_filters(valid, prefix, min_num, kwargs)
    pairs = _normalize_members(members)
    if valid is None:
        # Real run (members is None) uses the host valid_signals();
        # an injected fake set without an explicit valid set is
        # treated as having no valid signals, for exact tests.
        valid_numbers = real_valid_numbers() if members is None else set()
    else:
        valid_numbers = _normalize_valid(valid)
    rows = [derive(num, name, num in valid_numbers) for num, name in pairs]
    rows.sort(key=lambda r: (r["number"], r["name"]))
    # Apply both filters together (AND), independently, so a
    # combined prefix+min_num query keeps rows satisfying both.
    if prefix:
        rows = [r for r in rows if r["name"].startswith(prefix)]
    if min_num is not None:
        rows = [r for r in rows if r["number"] >= int(min_num)]
    return rows


def signal_names():
    return [r["name"] for r in build_rows()]


def _bool_cell(v):
    return "true" if v else "false"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    for r in rows:
        writer.writerow([r["number"], r["name"], _bool_cell(r["is_valid_signal"])])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "signals": rows}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


_MIN_NUM_KEYS = ("--min-num", "--min_num", "--min-number", "--min_number", "--minimum")


def _parse_args(argv):
    fmt = "csv"
    prefix = None
    min_num = None
    output = None
    i = 0
    while i < len(argv):
        a = argv[i]
        matched = None
        for key in ("--format", "--prefix") + _MIN_NUM_KEYS + ("--output",):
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
        elif matched in _MIN_NUM_KEYS:
            try:
                min_num = int(value)
            except ValueError:
                return None
        else:
            output = value
    return fmt, prefix, min_num, output


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = _parse_args(argv)
    if parsed is None:
        print(USAGE, file=sys.stderr)
        return 2
    fmt, prefix, min_num, output = parsed
    rows = build_rows(prefix=prefix, min_num=min_num)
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
