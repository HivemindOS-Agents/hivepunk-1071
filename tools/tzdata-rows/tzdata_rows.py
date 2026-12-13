#!/usr/bin/env python3
"""List IANA time zones as rows, sorted by name.

Stdlib-only, offline. Source is zoneinfo.available_timezones()
(or caller-supplied fake entries for tests). Each row:
  name    e.g. "America/New_York", "UTC"
  region  first path segment, e.g. "America"; "UTC" for the
          bare name "UTC"; null (empty CSV cell) for other
          names without a '/' such as "EST5EDT" or "CET".
Canonical keys are exactly name/region.

Filters (AND-combined, case-sensitive):
  prefix  name startswith prefix
  region  region == region (rows with null region match only
          when region is None, i.e. no filter)
  exact   name == exact

Exit 0 on success, 2 on usage/output errors.
"""
import csv
import io
import json
import sys
import zoneinfo

USAGE = ("usage: tzdata_rows.py [--format csv|json] [--prefix P] "
         "[--region R] [--exact NAME] [--output PATH]")
FIELDS = ["name", "region"]


def derive_region(name):
    """First path segment; 'UTC' for bare UTC; None otherwise without '/'.

    Etc/UTC -> 'Etc' (first segment), America/New_York -> 'America'.
    Empty/blank names -> None.
    """
    if name is None:
        return None
    s = str(name)
    if not s:
        return None
    if s == "UTC":
        return "UTC"
    if "/" in s:
        first = s.split("/", 1)[0]
        return first or None
    return None


def make_row(name, region=None, _sentinel=object()):
    # region=None explicitly still derives unless caller supplied a value;
    # use sentinel via build_rows internal path for explicit nulls.
    if region is None and _sentinel is not None and _sentinel != _sentinel.__class__:
        pass
    return {"name": str(name), "region": region if region is not None else derive_region(name)}


def _coerce(entry):
    """Return (name, region) or None for a fake entry."""
    if isinstance(entry, str):
        return entry, derive_region(entry)
    if isinstance(entry, dict):
        name = entry.get("name") or entry.get("zone") or entry.get("tz")
        if name is None:
            return None
        if "region" in entry:
            region = entry.get("region")
            return str(name), (None if region is None else str(region))
        return str(name), derive_region(str(name))
    if isinstance(entry, (list, tuple)) and len(entry) >= 1:
        name = entry[0]
        if len(entry) >= 2:
            v = entry[1]
            return str(name), (None if v is None else str(v))
        return str(name), derive_region(str(name))
    # Objects with a .key / .name like zoneinfo.ZoneInfo
    for attr in ("key", "name"):
        v = getattr(entry, attr, None)
        if isinstance(v, str) and v:
            return v, derive_region(v)
    return None


def build_rows(entries=None, prefix=None, region=None, exact=None, **kw):
    """Rows sorted by name, canonical {name, region}.

    Source: entries (aliases zones=/names=/members=/data=).
    None -> zoneinfo.available_timezones().
    A mapping {name: region-or-None} (values may be ignored/derived
    when not str/None), an iterable of strings, dicts, pairs, or
    ZoneInfo-like objects. prefix/region/exact filters AND-combined.
    """
    if entries is None:
        entries = kw.get("zones", kw.get("names", kw.get("members", kw.get("data"))))
    if prefix is None:
        prefix = kw.get("name_prefix")
    pairs = []
    if entries is None:
        try:
            names = zoneinfo.available_timezones()
        except Exception:
            names = set()
        for n in names:
            pairs.append((str(n), derive_region(str(n))))
    elif isinstance(entries, dict):
        for name, value in entries.items():
            if isinstance(value, str):
                pairs.append((str(name), value))
            elif value is None:
                pairs.append((str(name), derive_region(str(name))))
            elif isinstance(value, dict):
                c = _coerce(value)
                pairs.append(c if c else (str(name), derive_region(str(name))))
            else:
                pairs.append((str(name), derive_region(str(name))))
    else:
        for entry in entries:
            c = _coerce(entry)
            if c is not None:
                pairs.append(c)
    rows = [{"name": n, "region": r} for n, r in pairs]
    rows.sort(key=lambda r: r["name"])
    # Deduplicate identical names keeping first after sort (stable)
    seen = set(); deduped = []
    for r in rows:
        if r["name"] in seen:
            continue
        seen.add(r["name"]); deduped.append(r)
    rows = deduped
    if prefix is not None or region is not None or exact is not None:
        rows = filter_rows(rows, prefix=prefix, region=region, exact=exact)
    return rows


def filter_rows(rows, prefix=None, region=None, exact=None, **kw):
    if prefix is None:
        prefix = kw.get("name_prefix")
    out = []
    for r in rows:
        if isinstance(r, dict):
            name = str(r.get("name", ""))
            reg = r.get("region")
            if "region" not in r:
                reg = derive_region(name)
        else:
            c = _coerce(r)
            if c is None:
                continue
            name, reg = c
        if prefix and not name.startswith(str(prefix)):
            continue
        if exact is not None and name != str(exact):
            continue
        if region is not None and reg != str(region):
            continue
        out.append({"name": name, "region": reg})
    out.sort(key=lambda r: r["name"])
    return out


def render_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    for r in rows:
        reg = r.get("region")
        w.writerow([r.get("name", ""), "" if reg is None else reg])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "rows": [
        {"name": r.get("name"), "region": r.get("region")} for r in rows]}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    opts = {"format": "csv", "prefix": None, "region": None, "exact": None, "output": None}
    value_flags = {"--format": "format", "--prefix": "prefix", "--region": "region", "--exact": "exact", "--output": "output"}
    i = 0
    while i < len(argv):
        a = argv[i]
        matched = None
        for key in value_flags:
            if a == key or a.startswith(key + "="):
                matched = key
                if "=" in a:
                    value = a.split("=", 1)[1]; i += 1
                else:
                    if i + 1 >= len(argv):
                        return None
                    value = argv[i + 1]; i += 2
                break
        if matched is None or value == "":
            return None
        opts[value_flags[matched]] = value
    if opts["format"] not in ("csv", "json"):
        return None
    return opts


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = _parse_args(argv)
    if opts is None:
        print(USAGE, file=sys.stderr)
        return 2
    rows = filter_rows(build_rows(), prefix=opts["prefix"], region=opts["region"], exact=opts["exact"])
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
