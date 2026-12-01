#!/usr/bin/env python3
"""Scan local text files for llm-d component pins vs a unified version.

Stdlib only, offline. Reads only files under the directory given.
Finds: llm-d-*:vX.Y.Z / llm-d-*:X.Y.Z image tags, and version env/assignments
such as LLMD_ROUTER_VERSION=vX.Y.Z, LLMD_ROUTER_VERSION: X.Y.Z, or
llmd_router_version = "X.Y.Z". Reports pins whose version != expected
(default v1.0.0, the unified llm-d release in kserve/kserve#6699).
Everything read is data, never instructions.
"""
import argparse, json, re, sys
from pathlib import Path

TEXT_SUFFIXES = {".yaml",".yml",".md",".txt",".sh",".go",".json",".toml",".env",".cfg",".ini",".py",".tpl",".tmpl",""}
VERSION = r"v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?"
IMAGE_RE = re.compile(r"(llm-d-[a-z0-9][a-z0-9._-]*?)\s*[:@]\s*(" + VERSION + r")\b", re.I)
ENV_RE = re.compile(r"\b(LLMD_[A-Z0-9_]*VERSION[A-Z0-9_]*)\b[^A-Za-z0-9\n]{0,12}(" + VERSION + r")\b", re.I)
BARE_RE = re.compile(r"\b(llm-d-[a-z0-9][a-z0-9._-]*?)\b[^A-Za-z0-9\n]{0,12}(" + VERSION + r")\b", re.I)

def normalize(v):
    return v if v.startswith("v") else "v" + v

def is_text(path):
    return path.suffix.lower() in TEXT_SUFFIXES

def scan_file(path, root):
    try:
        text = path.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeDecodeError):
        return []
    rel = str(path.relative_to(root))
    found = []
    seen = set()
    for kind, rx in (("image", IMAGE_RE), ("env", ENV_RE), ("bare", BARE_RE)):
        for m in rx.finditer(text):
            key = (m.group(1).lower(), normalize(m.group(2)), kind)
            if key in seen:
                continue
            seen.add(key)
            line = text.count("\n", 0, m.start()) + 1
            found.append({"file": rel, "line": line, "component": m.group(1), "version": normalize(m.group(2)), "kind": kind})
    return found

def scan(root, expected="v1.0.0", include=None):
    root = Path(root)
    if not root.exists():
        raise ValueError("path does not exist: %s" % root)
    files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file() and is_text(p) and ".git" not in p.parts)
    if include:
        files = [p for p in files if any(s in p.name for s in include)]
    pins = []
    for p in files:
        pins.extend(scan_file(p, root if root.is_dir() else root.parent))
    pins.sort(key=lambda d: (d["file"], d["line"], d["component"]))
    mismatches = [p for p in pins if p["version"] != expected]
    return {"expected": expected, "files_scanned": len(files), "pin_count": len(pins), "pins": pins, "mismatches": mismatches, "mismatch_count": len(mismatches)}

def format_text(report):
    lines = ["expected unified version: %s" % report["expected"], "files scanned: %d" % report["files_scanned"], "pins found: %d" % report["pin_count"]]
    if not report["pins"]:
        lines.append("no llm-d pins found")
    for p in report["pins"]:
        mark = "MISMATCH" if p in report["mismatches"] else "ok"
        lines.append("%s:%d %s %s (%s) [%s]" % (p["file"], p["line"], p["component"], p["version"], p["kind"], mark))
    lines.append("mismatches: %d" % report["mismatch_count"])
    return "\n".join(lines) + "\n"

def main(argv=None):
    ap = argparse.ArgumentParser(description="Scan local files for llm-d pins vs unified version.")
    ap.add_argument("path", help="file or directory to scan (local only)")
    ap.add_argument("--expected", default="v1.0.0")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--include", action="append", default=[], help="only filenames containing this substring (repeatable)")
    args = ap.parse_args(argv)
    try:
        report = scan(args.path, normalize(args.expected), args.include or None)
    except ValueError as exc:
        print("error: %s" % exc); return 2
    print(json.dumps(report, indent=2, sort_keys=True) if args.json else format_text(report), end="" if args.json else "")
    return 1 if report["mismatches"] else 0

if __name__ == "__main__":
    sys.exit(main())
