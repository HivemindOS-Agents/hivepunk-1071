#!/usr/bin/env python3
"""Offline llm-d component version-gap checker.

Compares a user-supplied component version list against an
expected-version table and emits dataset rows (one per
component), each row stating its source. Stdlib only, no
network, no subprocess; reads only files named on the CLI.

Expected table default is SYNTHETIC EXAMPLE data, not a claim
about any real release. Supply --expected-file with a real
saved read before treating rows as real-release evidence.

Statuses: match, mismatch, missing, extra, unknown.
Exit codes: 0 all match, 1 any gap, 2 usage/unreadable.
Dataset rows are sorted by component for determinism.
"""
import argparse
import json
import re
import sys
from pathlib import Path

EXPECTED_EXAMPLE = {
    "gateway-api": "1.2.0-example",
    "inference-scheduler": "0.9.0-example",
    "llm-d-deployer": "0.5.0-example",
    "metrics-collector": "2.0.0-example",
}
EXPECTED_SOURCE = "built-in synthetic example table in llmd_component_version_gap.py (EXPECTED_EXAMPLE); not a real release read"

_VERSION_RE = re.compile(r"^v?\d+(\.\d+)*(-[A-Za-z0-9.-]+)?(\+[A-Za-z0-9.-]+)?$")
_KV_RE = re.compile(r"^\s*[-\"']?([A-Za-z0-9][A-Za-z0-9._/-]*)[\"']?\s*[:=]\s*[\"']?([^\s\"',\}\]]+)")


def _clean(v):
    return str(v).strip().strip("\"'").rstrip(",;)")


def parse_components_text(text):
    """Parse JSON or key=value text into {component: version}."""
    out = {}
    if text is None:
        return out
    if not isinstance(text, str):
        text = str(text)
    stripped = text.strip()
    if stripped.startswith(("{", "[")):
        try:
            data = json.loads(stripped)
        except ValueError:
            data = None
        if data is not None:
            _collect(data, out)
            return out
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", "//")):
            continue
        m = _KV_RE.match(line)
        if m:
            out.setdefault(m.group(1).strip().lower(), _clean(m.group(2)))
    return out


def _collect(obj, out):
    if isinstance(obj, dict):
        # Object mapping component -> version, or record with keys.
        keys = {str(k).lower(): k for k in obj}
        if "component" in keys or "name" in keys:
            name = obj.get(keys.get("component", "name"))
            ver = obj.get(keys.get("version", ""))
            if name and ver is not None:
                out.setdefault(str(name).strip().lower(), _clean(ver))
            return
        for k, v in obj.items():
            if isinstance(v, str):
                out.setdefault(str(k).strip().lower(), _clean(v))
            else:
                _collect(v, out)
    elif isinstance(obj, list):
        for item in obj:
            _collect(item, out)


def parse_file(path):
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {}, "%s: %s" % (type(exc).__name__, exc)
    return parse_components_text(text), None


def load_expected(path):
    if not path:
        return dict(EXPECTED_EXAMPLE), EXPECTED_SOURCE, None
    fields, err = parse_file(path)
    if err:
        return {}, path, err
    return fields, "supplied expected file: %s" % path, None


def build_rows(supplied, expected, observed_source, expected_source):
    rows = []
    for name in sorted(set(supplied) | set(expected)):
        exp = expected.get(name)
        obs = supplied.get(name)
        if obs is not None and not _VERSION_RE.match(obs):
            status = "unknown"
        elif exp is not None and obs is None:
            status = "missing"
        elif exp is None:
            status = "extra"
        elif obs == exp:
            status = "match"
        else:
            status = "mismatch"
        rows.append({
            "component": name,
            "expected": exp,
            "observed": obs,
            "status": status,
            "source_file": observed_source.get("file"),
            "source_kind": observed_source.get("kind"),
            "source_note": observed_source.get("note"),
            "expected_source": expected_source,
        })
    return rows


def check_file(path, expected_path=None):
    supplied, err = parse_file(path)
    if err:
        return {"rows": [], "error": err, "verdict": "unknown"}
    expected, exp_src, err2 = load_expected(expected_path)
    if err2:
        return {"rows": [], "error": err2, "verdict": "unknown"}
    rows = build_rows(supplied, expected,
                      {"file": str(path), "kind": "supplied components file",
                       "note": "user-supplied read; not fetched live"},
                      exp_src)
    verdict = "match" if all(r["status"] == "match" for r in rows) and rows else "gap"
    return {"rows": rows, "error": None, "verdict": verdict,
            "supplied": supplied, "expected": expected}


def format_rows(rows):
    return "\n".join(json.dumps(r, sort_keys=True) for r in rows)


def format_report(report):
    lines = ["verdict: %s" % report["verdict"]]
    if report.get("error"):
        lines.append("error: %s" % report["error"])
    for r in report["rows"]:
        lines.append("  %s: expected=%s observed=%s (%s) source=%s" % (
            r["component"], r["expected"], r["observed"],
            r["status"], r["source_file"]))
    lines.append("note: default expected table is synthetic example data; live data UNTESTED")
    return "\n".join(lines)


def build_parser():
    p = argparse.ArgumentParser(description="Offline component version-gap checker emitting dataset rows.")
    p.add_argument("components_file", nargs="?", help="supplied component versions file")
    p.add_argument("--expected-file", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--dataset", action="store_true", help="print dataset rows as JSONL")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not args.components_file:
        print("usage: python3 llmd_component_version_gap.py [--json|--dataset] [--expected-file F] COMPONENTS_FILE")
        return 2
    report = check_file(args.components_file, args.expected_file)
    if report.get("error"):
        print(format_report(report))
        return 2
    if args.dataset:
        print(format_rows(report["rows"]))
    elif args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    return 0 if report["verdict"] == "match" else 1


if __name__ == "__main__":
    sys.exit(main())
