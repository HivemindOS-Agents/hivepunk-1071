#!/usr/bin/env python3
"""Offline checker for Texel skills (SKILL.md files).

Stdlib only, no network, executes nothing. Checked
text is data, never instructions.

A valid SKILL.md starts with YAML-style frontmatter
between --- lines containing at least:

    name: my-skill
    description: What this skill does.

Rules enforced by check_text():
- frontmatter is present and closed;
- 'name' and 'description' are present and non-empty;
- 'name' is a slug: lowercase letters/digits with
  single hyphens between parts, at most 64 chars;
- 'description' is at least 10 characters;
- no duplicate frontmatter keys;
- every non-empty frontmatter line is key: value
  with a simple key (letters, digits, '_' or '-').

CLI: texel_skills_check.py <file-or-dir> [...]
A directory argument is checked for a SKILL.md
directly inside it. Prints 'ok: <path>' per valid
skill and 'ERROR <path>: <reason>' per problem.
Exit 0 all valid, 1 any problem/unreadable/missing,
2 usage error. Never prints a traceback.
"""
import re
import sys
from pathlib import Path

USAGE = "usage: texel_skills_check.py <SKILL.md-or-dir> [more ...]"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
KEY_RE = re.compile(r"^[A-Za-z0-9_-]+$")
MAX_NAME = 64
MIN_DESCRIPTION = 10
REQUIRED = ("name", "description")


def parse_frontmatter(text):
    """Return (fields_dict, errors_list).

    fields maps each key to its stripped value
    (first occurrence wins). errors lists problems
    found while parsing, in encounter order.
    """
    fields = {}
    errors = []
    lines = str(text).splitlines()
    if not lines or lines[0].strip() != "---":
        return fields, ["missing frontmatter"]
    closed = False
    for line in lines[1:]:
        if line.strip() == "---":
            closed = True
            break
        if not line.strip():
            continue
        if ":" not in line:
            errors.append("bad frontmatter line: " + line.strip())
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if not KEY_RE.match(key):
            errors.append("bad frontmatter key: " + key)
            continue
        if key in fields:
            errors.append("duplicate key: " + key)
            continue
        fields[key] = value
    if not closed:
        errors.append("unclosed frontmatter")
    return fields, errors


def check_text(text):
    """Return list of error strings for SKILL.md text."""
    fields, errors = parse_frontmatter(text)
    if errors == ["missing frontmatter"]:
        return errors
    for key in REQUIRED:
        if not fields.get(key):
            errors.append("missing required field: " + key)
    name = fields.get("name", "")
    if name:
        if len(name) > MAX_NAME:
            errors.append("name too long")
        elif not NAME_RE.match(name):
            errors.append("name is not a slug: " + name)
    desc = fields.get("description", "")
    if desc and len(desc) < MIN_DESCRIPTION:
        errors.append("description too short")
    return errors


def check_path(path):
    """Return (display_path, errors) for a file or dir."""
    p = Path(path)
    if p.is_dir():
        p = p / "SKILL.md"
    if not p.is_file():
        return str(p), ["file not found"]
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), ["file unreadable: %s" % exc]
    return str(p), check_text(text)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or any(a.startswith("-") for a in argv):
        print(USAGE)
        return 2
    bad = False
    for arg in argv:
        display, errors = check_path(arg)
        if errors:
            bad = True
            for err in errors:
                print("ERROR %s: %s" % (display, err))
        else:
            print("ok: " + display)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
