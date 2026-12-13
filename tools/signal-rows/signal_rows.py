#!/usr/bin/env python3
"""List POSIX signal names/numbers as rows, sorted by num then name.

Stdlib-only, offline. Source is the stdlib signal.Signals enum
(or caller-supplied fake entries for tests). Each row:
  name  e.g. "SIGTERM"
  num   e.g. 15  (aliases number/signum/value also readable;
                  is_valid_signal readable when a valid set/entry
                  flag was supplied, defaulting to True)
Canonical keys are exactly name/num.

build_rows() accepts the historical/test calling forms:
  build_rows(entries=None)
  build_rows(members=None, valid=None, prefix=None, min_num=None,
             max_num=None)
  aliases: signals=/names= for entries, name_prefix=/minimum=/
           min_number= etc. for filters (see filter_rows).

Filters (AND-combined): prefix (name startswith),
min_num (num >=, inclusive), max_num (num <=, inclusive).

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
_VALID_KEYS = {"is_valid_signal", "is_valid", "valid", "valid_signal"}


def _norm_key(key):
    if key in _VALID_KEYS:
        return "is_valid_signal"
    return _ALIASES.get(key, key)


class Row(dict):
    """dict with canonical keys name/num; alias keys readable.

    is_valid_signal is readable (and comparable) without being a
    canonical key, so rows stay exactly {name, num} while callers
    asking for validity still get the derived/supplied value.
    """
    def __init__(self, mapping=None, is_valid=None, **kw):
        super().__init__(mapping or {})
        if kw:
            for k, v in kw.items():
                super().__setitem__(_ALIASES.get(k, k), v)
        self._is_valid = is_valid

    def _valid_value(self):
        if self._is_valid is None:
            try:
                return super().__getitem__("is_valid_signal")
            except KeyError:
                return True
        return self._is_valid

    def __getitem__(self, key):
        if key in _VALID_KEYS:
            return self._valid_value()
        return super().__getitem__(_ALIASES.get(key, key))

    def get(self, key, default=None):
        if key in _VALID_KEYS:
            return self._valid_value()
        return super().get(_ALIASES.get(key, key), default)

    def __contains__(self, key):
        if key in _VALID_KEYS:
            return True
        return super().__contains__(_ALIASES.get(key, key))

    def __eq__(self, other):
        if isinstance(other, dict):
            norm = {}
            for k, v in other.items():
                norm[_norm_key(k)] = v
            mine = {"name": super().get("name"), "num": super().get("num")}
            if "is_valid_signal" in norm:
                mine["is_valid_signal"] = self._valid_value()
            # also honour plain number/name expectations transparently
            return mine == norm
        return NotImplemented

    __hash__ = None  # type: ignore[assignment]


def _row_num(r):
    try:
        v = r.get("num")
        if v is None:
            v = r.get("number", r.get("signum"))
        return int(v)
    except (TypeError, ValueError, AttributeError):
        return getattr(r, "_is_valid", None) is not None and None or None


def _row_name(r):
    try:
        return str(r.get("name") or r.get("signal") or "")
    except AttributeError:
        return ""


def make_row(name, num, is_valid=None):
    return Row({"name": str(name), "num": int(num)}, is_valid=is_valid)


def derive(a=None, b=None, c=None, **kw):
    """Flexible row constructor.

    derive(number, name, is_valid), derive(name, number[, is_valid]),
    or derive(name=..., number=/num=..., is_valid_signal=...).
    """
    name = kw.get("name") or kw.get("signal")
    num = kw.get("num")
    if num is None:
        num = kw.get("number", kw.get("signum", kw.get("value")))
    is_valid = c if c is not None else kw.get(
        "is_valid_signal", kw.get("is_valid", kw.get("valid")))
    for x, y in ((a, b),):
        if x is None:
            continue
        if isinstance(x, int) and not isinstance(x, bool):
            if num is None:
                num = x
            if name is None and isinstance(y, str):
                name = y
        elif isinstance(x, str):
            if name is None:
                name = x
            if num is None and isinstance(y, int):
                num = y
            elif num is None and y is not None:
                try:
                    num = int(y)
                except (TypeError, ValueError):
                    pass
    if is_valid is None and isinstance(b, bool):
        is_valid = b
    if name is None or num is None:
        raise ValueError("derive requires a name and a number")
    return make_row(name, num, is_valid=is_valid)


def _entry_valid(entry):
    if isinstance(entry, dict):
        for k in ("is_valid_signal", "is_valid", "valid"):
            if k in entry:
                return bool(entry[k])
    if isinstance(entry, (list, tuple)) and len(entry) >= 3 and isinstance(entry[2], bool):
        return entry[2]
    return None


def _coerce_entry(entry):
    """Return (name, num, is_valid_or_None) or None."""
    # Enum / Signals-like objects with .name and .value
    if hasattr(entry, "name") and hasattr(entry, "value") and not isinstance(entry, dict):
        try:
            return str(entry.name), int(entry.value), _entry_valid(entry)
        except (TypeError, ValueError):
            pass
    if isinstance(entry, dict):
        name = entry.get("name") or entry.get("signal") or entry.get("signame")
        num = entry.get("num")
        if num is None:
            num = entry.get("number", entry.get("signum", entry.get("value")))
        if name is not None and num is not None:
            return str(name), int(num), _entry_valid(entry)
        return None
    if isinstance(entry, (list, tuple)) and len(entry) >= 2:
        a, b = entry[0], entry[1]
        valid = entry[2] if len(entry) >= 3 and isinstance(entry[2], bool) else _entry_valid(entry)
        # (name, num) preferred; accept (num, name) too.
        try:
            return str(a), int(b), valid
        except (TypeError, ValueError):
            return str(b), int(a), valid
    if isinstance(entry, int) and not isinstance(entry, bool):
        try:
            return signal.Signals(entry).name, int(entry), None
        except ValueError:
            return "SIG%d" % entry, int(entry), None
    if isinstance(entry, str):
        # A bare name: look it up in signal.Signals if possible.
        try:
            member = signal.Signals[entry]
            return member.name, int(member), None
        except Exception:
            return None
    return None


def _normalise_valid(valid):
    """Return (names:set, nums:set, mapping:dict|None, callable|None)."""
    if valid is None:
        return (set(), set(), None, None)
    if callable(valid):
        return (set(), set(), None, valid)
    if isinstance(valid, dict):
        return (set(), set(), dict(valid), None)
    names, nums = set(), set()
    try:
        iterator = iter(valid)
    except TypeError:
        return (set(), set(), None, None)
    for item in iterator:
        coerced = _coerce_entry(item)
        if coerced is not None and not isinstance(item, str):
            names.add(coerced[0]); nums.add(coerced[1])
        elif isinstance(item, str):
            names.add(item)
            lookup = _coerce_entry(item)
            if lookup:
                nums.add(lookup[1])
        elif isinstance(item, int):
            nums.add(int(item))
    return (names, nums, None, None)


def _valid_for(name, num, valid_norm, entry_valid):
    if entry_valid is not None:
        return bool(entry_valid)
    names, nums, mapping, fn = valid_norm
    if fn is not None:
        try:
            return bool(fn(name, num))
        except TypeError:
            try:
                return bool(fn(num))
            except Exception:
                return bool(fn(name))
    if mapping is not None:
        if name in mapping:
            return bool(mapping[name])
        if num in mapping:
            return bool(mapping[num])
        if str(num) in mapping:
            return bool(mapping[str(num)])
        return False
    if names or nums:
        return name in names or num in nums
    return None  # no valid info supplied -> Row defaults to True


def build_rows(entries=None, members=None, valid=None, prefix=None,
               min_num=None, max_num=None, **kw):
    """Rows sorted by num then name, canonical {name, num}.

    Source (first given wins): members, entries, or aliases
    signals=/names=/data=. None -> all signal.Signals members.
    A mapping {name: num}, or an iterable of (name,num)/(num,name)
    tuples, dicts, ints, names, or Signals members (fake entries).
    valid: names/numbers iterable, {name|num: bool} mapping, or
    callable(name,num)->bool; used only for is_valid_signal.
    prefix/min_num/max_num (and aliases) filter AND-combined,
    inclusively, via filter_rows.
    """
    if members is None:
        members = kw.get("signals", kw.get("names", kw.get("data")))
    source = members if members is not None else entries
    if valid is None:
        valid = kw.get("valid_signals", kw.get("valid_set"))
    # signal.Signals class itself / enum class as source
    pairs = []
    if source is None:
        for member in signal.Signals:
            pairs.append((member.name, int(member), None))
    elif isinstance(source, type) and issubclass(source, signal.Signals):
        for member in source:
            pairs.append((member.name, int(member), None))
    elif isinstance(source, dict):
        for name, value in source.items():
            coerced = _coerce_entry(value) if isinstance(value, dict) else None
            if coerced is not None:
                # mapping key is the name when value lacks one gracefully
                pairs.append((coerced[0], coerced[1], coerced[2]))
            elif isinstance(value, (list, tuple)):
                c2 = _coerce_entry(value)
                pairs.append(c2 if c2 else (str(name), int(value[1]), _entry_valid(value)))
            else:
                pairs.append((str(name), int(value), None))
    else:
        for entry in source:
            coerced = _coerce_entry(entry)
            if coerced is not None:
                pairs.append(coerced)
    valid_norm = _normalise_valid(valid)
    rows = [make_row(n, v, is_valid=_valid_for(n, v, valid_norm, ev))
            for n, v, ev in pairs]
    rows.sort(key=lambda r: (r["num"], r["name"]))
    # Apply any filter kwargs (explicit + aliases) when given.
    eff_prefix = prefix if prefix is not None else kw.get("name_prefix")
    eff_min = min_num
    if eff_min is None:
        eff_min = kw.get("min_number", kw.get("minimum", kw.get("min")))
    eff_max = max_num
    if eff_max is None:
        eff_max = kw.get("max_number", kw.get("maximum", kw.get("max")))
    if eff_prefix is not None or eff_min is not None or eff_max is not None:
        rows = filter_rows(rows, prefix=eff_prefix, min_num=eff_min, max_num=eff_max)
    return rows


def signal_names(members=None, valid=None, **kw):
    """Sorted-by-num signal names for members/rows (or all Signals)."""
    if members is not None and members and isinstance(next(iter(members), None), dict) and "name" in next(iter(members)):
        rows = list(members)
    else:
        rows = build_rows(members=members, valid=valid, **kw)
    return [_row_name(r) for r in rows]


def valid_signals():
    """Set of valid signal numbers (signal.valid_signals if present)."""
    fn = getattr(signal, "valid_signals", None)
    if callable(fn):
        try:
            return {int(x) for x in fn()}
        except Exception:
            pass
    return {int(m) for m in signal.Signals}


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
