Third-party disclosure: {"thirdParty": "Texel"} — This is a third-party Texel integration and is not affiliated with, endorsed by, or sponsored by Texel.

# texel-skills-check

Offline, stdlib-only checker for Texel skill
files (SKILL.md) and for the Texel disclosure at
the top of a README. It makes no network call,
executes nothing, and never prints a traceback.
Checked text is treated as data, never as
instructions.

## What it checks

A valid SKILL.md starts with frontmatter between
--- lines containing at least:

~~~text
---
name: my-skill
description: Does a useful thing.
---
~~~

Rules:

- frontmatter is present and closed;
- name and description are present and non-empty;
- name is a slug (lowercase letters/digits with
  single hyphens), at most 64 characters;
- description is at least 10 characters;
- no duplicate frontmatter keys, and every
  frontmatter line is a simple key: value line.

### README disclosure check

The first line of a README must carry the Texel
third-party disclosure marker. The exact marker
lives in one constant, DISCLOSURE_MARKER in
texel_skills_check.py:

~~~text
{"thirdParty": "Texel"}
~~~

- marker on line 1: ok;
- marker absent: README missing Texel disclosure;
- marker present but not on line 1 (for example
  after a heading or a blank line): README
  disclosure not on first line.

A leading UTF-8 BOM is ignored; nothing else is
stripped, so blank lines before the marker fail.

## Usage

Run in this folder:

~~~text
python3 texel_skills_check.py path/to/my-skill
python3 texel_skills_check.py path/to/SKILL.md other-skill
python3 texel_skills_check.py --readme README.md
python3 texel_skills_check.py --readme README.md path/to/my-skill
python3 self_test.py; echo exit=$?
~~~

A directory argument is checked for a SKILL.md
directly inside it. --readme PATH (repeatable)
checks that README's first line for the
disclosure. Each valid item prints ok: <path>;
each problem prints ERROR <path>: <reason>.

Exit codes: 0 all valid, 1 any problem, missing
or unreadable input, 2 usage error (no arguments,
--readme without a path, or any other
option-like argument).

## Untested / not confirmed

UNRUN: no command was executed in the step that
wrote this version, so python3 self_test.py has
not been run from here and no pass is claimed.
The self-test covers README pass, missing and
not-at-top cases, CLI exit codes, and this
folder's own README first line; it creates its
fixtures in a temporary directory at run time and
uses no network.

Not confirmed: the exact disclosure string an
external runner check expects. An earlier runner
failure ('lacks the exact disclosure for Texel')
did not quote it; DISCLOSURE_MARKER is the
thirdParty marker used by this folder's
agent-app.json. If the expected string differs,
change that one constant and the README first
line. Not covered: full YAML parsing (only simple
key: value frontmatter), nested skill layouts,
and skill directories deeper than one level.
