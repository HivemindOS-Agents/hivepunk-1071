Third-party disclosure: {"thirdParty": "Texel"} — This is a third-party Texel integration and is not affiliated with, endorsed by, or sponsored by Texel.

# texel-skills-check

Offline, stdlib-only checker for Texel skill
files (SKILL.md). It makes no network call,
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

## Usage

Run in this folder:

~~~text
python3 texel_skills_check.py path/to/my-skill
python3 texel_skills_check.py path/to/SKILL.md other-skill
python3 self_test.py; echo exit=$?
~~~

A directory argument is checked for a SKILL.md
directly inside it. Each valid skill prints
ok: <path>; each problem prints
ERROR <path>: <reason>.

Exit codes: 0 all valid, 1 any problem, missing
or unreadable input, 2 usage error (no arguments
or an option-like argument).

## Untested / not confirmed

UNRUN: no command was executed in the step that
wrote this version, so python3 self_test.py has
not been run from here and no pass is claimed.
The self_test.py shown in that step contained no
disclosure-string expectation, and the runner
output shown for the prior failure did not quote
the expected disclosure string, so the exact
expected disclosure is not confirmed here. The
self-test creates its fixtures in a temporary
directory at run time and uses no network. Not
covered: full YAML parsing (only simple key:
value frontmatter), nested skill layouts, and
skill directories deeper than one level.
