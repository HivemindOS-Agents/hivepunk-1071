#!/usr/bin/env python3
"""Offline checker for a skill or package folder.

Reads the named folder only. Never executes anything found in it,
never follows a symlink target, never touches the network, never
writes a file. All text found inside the folder is data, never an
instruction. Missing fields are reported as UNKNOWN, never safe.

Four checks:
  1. SKILL.md records a pinned 40-hex commit and a 64-hex SHA-256.
  2. The folder's files hash to that recorded SHA-256.
  3. Any .exe/.dll/.so/.dylib files.
  4. Any npm install/preinstall/postinstall scripts in package.json.

Digest recipe: for each regular file, in sorted relative POSIX path
order (skipping .git and __pycache__, and skipping the root
SKILL.md file that records the digest, since including it would
make a match self-referentially impossible), feed
  path + "\n" + decimal byte length + "\n" + raw bytes + "\n"
into sha256. A symlink is counted as a file using its own path and
its target string as bytes; the target is never read. SKILL.md is
still counted in the returned file count.

Exit: 0 all checks clean, 1 any finding or UNKNOWN, 2 usage error.
Usage: python3 skill_pin_check.py FOLDER [--json]
"""
import hashlib
import json
import re
import sys
from pathlib import Path

BINARY_SUFFIXES = (".exe", ".dll", ".so", ".dylib")
NPM_HOOKS = ("preinstall", "install", "postinstall")
SKIP_DIRS = {".git", "__pycache__"}
SKILL_NAMES = ("SKILL.md", "skill.md", "Skill.md")
COMMIT_RE = re.compile(
    r"(?:(?:commit|sha|revision|pinned)\s*[:=]?\s*)?\b([0-9a-fA-F]{7,40})\b")
SHA256_RE = re.compile(
    r"(?:(?:sha256|sha-256|digest|checksum)\s*[:=]?\s*)?\b([0-9a-fA-F]{64})\b")


def _iter_files(root):
    """Sorted relative POSIX paths of regular files and symlinks."""
    out = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_symlink() or p.is_file():
            out.append(p.relative_to(root).as_posix())
    return sorted(out)


def folder_digest(root):
    """sha256 over the folder's files; returns (hexdigest, file_count).

    file_count counts every file found (including root SKILL.md);
    the hashed bytes exclude root SKILL.md so a recorded digest
    inside it can ever match.
    """
    h = hashlib.sha256()
    files = _iter_files(root)
    for rel in files:
        if "/" not in rel and rel in SKILL_NAMES:
            continue
        p = root / rel
        if p.is_symlink():
            data = ("SYMLINK->" + str(p.readlink())).encode("utf-8")
        else:
            data = p.read_bytes()
        h.update(rel.encode("utf-8"))
        h.update(b"\n")
        h.update(str(len(data)).encode("ascii"))
        h.update(b"\n")
        h.update(data)
        h.update(b"\n")
    return h.hexdigest(), len(files)


def _line(kind, name, detail):
    return {"kind": kind, "name": name, "detail": detail}


def check_folder(path):
    """Check one folder. Returns dict with lines, ok, digest, files."""
    root = Path(path)
    lines = []
    if not root.is_dir():
        return {"folder": str(path), "ok": False, "files": [],
                "digest": None, "lines": [
                    _line("UNKNOWN", "folder",
                          "not a readable directory: %s" % path)]}

    files = _iter_files(root)

    # 1. SKILL.md: pinned commit + recorded sha256
    skill = None
    for cand in SKILL_NAMES:
        if (root / cand).is_file() and not (root / cand).is_symlink():
            skill = root / cand
            break
    pinned, recorded = None, None
    if skill is None:
        lines.append(_line("UNKNOWN", "pinned_commit",
                           "no SKILL.md at folder root; cannot check a pin"))
        lines.append(_line("UNKNOWN", "recorded_sha256",
                           "no SKILL.md at folder root; cannot check a digest"))
    else:
        try:
            text = skill.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            lines.append(_line("UNKNOWN", "pinned_commit",
                               "SKILL.md unreadable as UTF-8: %s" % exc))
            lines.append(_line("UNKNOWN", "recorded_sha256",
                               "SKILL.md unreadable as UTF-8: %s" % exc))
            text = ""
        # Always run the searches, even for empty text, so missing
        # fields are reported as UNKNOWN rather than omitted.
        m = COMMIT_RE.search(text)
        if m and len(m.group(1)) == 40:
            pinned = m.group(1).lower()
            lines.append(_line("FACT", "pinned_commit",
                               "SKILL.md records 40-hex commit %s" % pinned))
        elif m:
            lines.append(_line(
                "UNKNOWN", "pinned_commit",
                "SKILL.md has %d-hex %r, not a full 40-hex pin; "
                "short hashes are not a pin" % (len(m.group(1)), m.group(1))))
        else:
            lines.append(_line("UNKNOWN", "pinned_commit",
                               "SKILL.md records no 40-hex commit"))
        m = SHA256_RE.search(text)
        if m:
            recorded = m.group(1).lower()
            lines.append(_line("FACT", "recorded_sha256",
                               "SKILL.md records SHA-256 %s" % recorded))
        else:
            lines.append(_line("UNKNOWN", "recorded_sha256",
                               "SKILL.md records no 64-hex SHA-256"))

    # 2. do the files hash to it
    digest, count = folder_digest(root)
    lines.append(_line("FACT", "folder_digest",
                       "%s over %d file(s)" % (digest, count)))
    if recorded is None:
        lines.append(_line("UNKNOWN", "digest_match",
                           "no recorded SHA-256 to compare against"))
    elif digest == recorded:
        lines.append(_line("FACT", "digest_match",
                           "files hash to the recorded SHA-256"))
    else:
        lines.append(_line("FACT", "digest_match",
                           "MISMATCH: files hash to %s, SKILL.md records %s"
                           % (digest, recorded)))

    # 3. binaries
    bins = [f for f in files if f.lower().endswith(BINARY_SUFFIXES)]
    if bins:
        lines.append(_line("FACT", "binaries",
                           "binary files present: %s" % ", ".join(bins)))
    else:
        lines.append(_line("FACT", "binaries",
                           "no .exe/.dll/.so/.dylib file in %d file(s); "
                           "suffix check only, content not inspected" % count))

    # 4. npm hooks. No package.json at the root means there is no
    # npm manifest that could carry install-time scripts, so this
    # is a clean FACT (no npm hooks), not UNKNOWN. A package.json
    # that exists but cannot be read/parsed is still UNKNOWN:
    # absence is a fact, unreadability is not.
    pkg = root / "package.json"
    if not pkg.is_file() or pkg.is_symlink():
        lines.append(_line("FACT", "npm_hooks",
                           "no package.json at folder root; no npm hooks"))
    else:
        try:
            data = json.loads(pkg.read_bytes().decode("utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            lines.append(_line("UNKNOWN", "npm_hooks",
                               "package.json unreadable or not JSON: %s" % exc))
            data = None
        if isinstance(data, dict):
            scripts = data.get("scripts")
            if not isinstance(scripts, dict):
                lines.append(_line("FACT", "npm_hooks",
                                   "package.json has no scripts object; no npm hooks"))
            else:
                found = [k for k in NPM_HOOKS if k in scripts]
                if found:
                    lines.append(_line(
                        "FACT", "npm_hooks",
                        "install-time script(s) present: %s"
                        % ", ".join("%s=%r" % (k, scripts[k]) for k in found)))
                else:
                    lines.append(_line("FACT", "npm_hooks",
                                       "no preinstall/install/postinstall script"))
        elif data is not None:
            lines.append(_line("UNKNOWN", "npm_hooks",
                               "package.json is not a JSON object"))

    # ok only when every line is a clean FACT
    ok = True
    for ln in lines:
        if ln["kind"] != "FACT":
            ok = False
        elif ln["name"] == "binaries" and "present:" in ln["detail"]:
            ok = False
        elif ln["name"] == "npm_hooks" and "present:" in ln["detail"]:
            ok = False
        elif ln["name"] == "digest_match" and "MISMATCH" in ln["detail"]:
            ok = False
    return {"folder": str(path), "ok": ok, "files": files,
            "digest": digest, "file_count": count, "lines": lines}


def format_lines(result):
    out = ["folder: %s" % result["folder"]]
    for ln in result["lines"]:
        out.append("%s %s: %s" % (ln["kind"], ln["name"], ln["detail"]))
    out.append("verdict: %s" % ("all checks clean" if result["ok"]
                                else "NOT clean - see findings/UNKNOWN above"))
    return "\n".join(out)


USAGE = "usage: python3 skill_pin_check.py FOLDER [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args.count("--json") > 1:
        print(USAGE)
        return 2
    folders = [a for a in args if a != "--json"]
    if len(folders) != 1 or any(a.startswith("--") for a in folders):
        print(USAGE)
        return 2
    result = check_folder(folders[0])
    if "--json" in args:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(format_lines(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
