#!/usr/bin/env python3
"""List Python stdlib top-level modules as rows, sorted by name.

Stdlib-only, offline. Source is sys.stdlib_module_names when
available (Python 3.10+), else the stdlib_module_names backport
module if importable, else top-level names found by scanning
the stdlib directory. Caller-supplied fake entries are also
supported for tests.

Each row:
  name        top-level module name, e.g. "json"
  is_package  True if the module is a package (its spec has
              submodule_search_locations), False if a plain
              module/builtin, None when not determinable
              without importing it. CSV renders None as empty,
              JSON renders it as null.

Filters (AND-combined): --prefix P (name startswith P,
case-sensitive), --package-only (keep only is_package True).

Exit 0 on success, 2 on usage/output errors.
"""
import csv
import importlib.util
import io
import json
import os
import sys

USAGE = ("usage: stdlib_module_rows.py [--format csv|json] "
         "[--prefix P] [--package-only[=true|false]] [--output PATH]")
FIELDS = ["name", "is_package"]
_TRUE = {"true", "1", "yes", "y", "on"}
_FALSE = {"false", "0", "no", "n", "off"}


def module_names():
    """Sorted top-level stdlib module names for this interpreter."""
    names = getattr(sys, "stdlib_module_names", None)
    if names:
        return sorted(names)
    try:
        import stdlib_module_names as backport  # type: ignore
        return sorted(backport.stdlib_module_names)
    except Exception:
        pass
    # Fallback: scan the stdlib directory for top-level entries.
    found = set()
    for path in sys.path:
        if not path:
            continue
        try:
            entries = os.listdir(path)
        except OSError:
            continue
        for entry in entries:
            if entry.endswith(".py") and entry != "__init__.py":
                found.add(entry[:-3])
            elif os.path.isdir(os.path.join(path, entry)) and "__init__" in entry:
                found.add(entry)
            elif os.path.isdir(os.path.join(path, entry)):
                # packages may be namespace dirs under stdlib path
                if os.path.exists(os.path.join(path, entry, "__init__.py")):
                    found.add(entry)
        if found:
            break
    return sorted(found)


def derive_is_package(name):
    """True/False/None for a module name, without importing it."""
    try:
        spec = importlib.util.find_spec(str(name))
    except Exception:
        return None
    if spec is None:
        return None
    return spec.submodule_search_locations is not None


def make_row(name, is_package=None):
    if is_package is not None:
        is_package = bool(is_package)
    return {"name": str(name), "is_package": is_package}


def derive(name, is_package=None):
    return make_row(name, is_package)


def _coerce_entry(entry, package_map=None):
    """Return (name, is_package_or_None) or None."""
    if isinstance(entry, dict):
        name = entry.get("name") or entry.get("module")
        if name is None:
            return None
        pkg = entry.get("is_package", entry.get("package", entry.get("is_pkg")))
        if pkg is None and package_map is not None:
            pkg = package_map.get(str(name))
        return str(name), (None if pkg is None else bool(pkg))
    if isinstance(entry, (list, tuple)) and len(entry) >= 1:
        name = entry[0]
        pkg = entry[1] if len(entry) >= 2 else None
        if pkg is None and package_map is not None:
            pkg = package_map.get(str(name))
        return str(name), (None if pkg is None else bool(pkg))
    if isinstance(entry, str):
        pkg = package_map.get(entry) if package_map else None
        return entry, (None if pkg is None else bool(pkg))
    return None


def build_rows(entries=None, packages=None, prefix=None, package_only=False, **kw):
    """Rows sorted by name.

    entries=None: real stdlib names with is_package derived via
      find_spec; `packages` may be an iterable of known-package
      names, or a mapping name->bool, to override derivation.
    Otherwise: mapping {name: bool|None} or iterable of names,
      (name, is_package) pairs, or dicts (fake entries).
    prefix/package_only filters are applied (AND) when given.
    Aliases: `names` for entries, `package_names` for packages.
    """
    if entries is None:
        entries = kw.get("names")
    if packages is None:
        packages = kw.get("package_names", kw.get("package_map"))
    pkg_map = None
    if isinstance(packages, dict):
        pkg_map = {str(k): (None if v is None else bool(v)) for k, v in packages.items()}
    elif packages is not None:
        pkg_map = {str(p): True for p in packages}
    pairs = []
    if entries is None:
        for name in module_names():
            if pkg_map is not None and name in pkg_map:
                pairs.append((name, pkg_map[name]))
            else:
                pairs.append((name, derive_is_package(name)))
    elif isinstance(entries, dict):
        for name, value in entries.items():
            if isinstance(value, dict):
                coerced = _coerce_entry(value)
                pairs.append(coerced if coerced else (str(name), pkg_map.get(str(name)) if pkg_map else None))
            else:
                pairs.append((str(name), None if value is None else bool(value)))
    else:
        for entry in entries:
            coerced = _coerce_entry(entry, pkg_map)
            if coerced is not None:
                pairs.append(coerced)
    rows = [make_row(n, p) for n, p in pairs]
    rows.sort(key=lambda r: r["name"])
    return filter_rows(rows, prefix=prefix, package_only=package_only)


def filter_rows(rows, prefix=None, package_only=False, **kw):
    if prefix is None:
        prefix = kw.get("name_prefix")
    if not package_only:
        package_only = kw.get("packages_only", kw.get("is_package", False))
    out = []
    for r in rows:
        if isinstance(r, dict):
            name = str(r.get("name") or r.get("module") or "")
            pkg = r.get("is_package", r.get("package"))
        else:
            continue
        if prefix and not name.startswith(str(prefix)):
            continue
        if package_only and pkg is not True:
            continue
        out.append(r)
    return out


def _cell(value):
    if value is True:
        return "true"
    if value is False:
        return "false"
    return ""


def render_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    for r in rows:
        w.writerow([r["name"], _cell(r.get("is_package"))])
    return buf.getvalue()


def render_json(rows):
    payload = {"count": len(rows), "rows": [
        {"name": r["name"], "is_package": r.get("is_package")} for r in rows]}
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def render(rows, fmt):
    return render_json(rows) if fmt == "json" else render_csv(rows)


def _parse_args(argv):
    opts = {"format": "csv", "prefix": None, "package_only": False, "output": None}
    value_flags = {"--format": "format", "--prefix": "prefix", "--output": "output"}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--package-only", "--package_only"):
            opts["package_only"] = True
            i += 1
            continue
        matched = None
        for key in list(value_flags) + ["--package-only", "--package_only"]:
            if a == key or a.startswith(key + "="):
                matched = key
                if "=" in a:
                    value = a.split("=", 1)[1]
                    i += 1
                elif key in ("--package-only", "--package_only"):
                    opts["package_only"] = True
                    value = None
                    i += 1
                else:
                    if i + 1 >= len(argv):
                        return None
                    value = argv[i + 1]
                    i += 2
                break
        if matched is None:
            return None
        if matched in ("--package-only", "--package_only"):
            if value is None:
                pass
            elif value.lower() in _TRUE:
                opts["package_only"] = True
            elif value.lower() in _FALSE:
                opts["package_only"] = False
            else:
                return None
            continue
        if value == "":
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
    rows = build_rows(prefix=opts["prefix"], package_only=opts["package_only"])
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
