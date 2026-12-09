# skill-pin-checker

opportunity: none

Offline, stdlib-only checker for pinned dependencies.
It makes no network call, executes nothing, and
treats checked text as data, never instructions.

## What it checks

A pins file (default `pins.txt`) holds one exact pin
per line: `name==version` or `name@version`.
Blank lines and `#` comments are ignored. Per input
it reports four checks:

- pin_format: every line is a well-formed pin;
- unpinned: no bare names, ranges (`>=`, `<`, ...),
  `latest` or wildcard versions;
- duplicate: no pin name repeated (case-insensitive);
- npm_hooks: PASS if the folder contains an npm/hooks
  config (`package.json`, `.npmrc`, `.husky` or
  `hooks/`), otherwise **UNKNOWN**.

UNKNOWN is informational: it is printed as
`npm_hooks=UNKNOWN` without failing the result.
`ok` is False (CLI exit 1) only on a FAIL finding
or a missing/unreadable file. This is the clean-pin
rule: a clean pin folder with no npm config passes
while still reporting `npm_hooks=UNKNOWN`.

## Usage

Run in this folder:

~~~text
python3 skill_pin_checker.py path/to/pin-folder
python3 skill_pin_checker.py pins.txt other/pins.txt
python3 skill_pin_checker.py --pins requirements-pinned.txt myfolder
python3 self_test.py; echo exit=$?
~~~

A directory argument is checked for `pins.txt`
(or the `--pins` name) directly inside it. A file
argument is checked as a pins file. Each input
prints `ok: <path> (npm_hooks=PASS|UNKNOWN)` on
success, `FAIL: <path> (npm_hooks=...)` plus one
`FINDING <path>: <reason>` line per FAIL finding
and an `UNKNOWN <path>: npm_hooks: UNKNOWN ...`
line when npm_hooks is unknown.

Exit codes: 0 ok (UNKNOWN allowed), 1 any FAIL or
missing/unreadable input, 2 usage error (no inputs,
--pins without a value, unknown option).
No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so `python3 self_test.py` has not been run
from here and no pass is claimed; see ARTIFACTS.md.
The self-test builds fixtures in a temporary
directory at run time (clean pin, @-pins, range/
latest/wildcard, malformed, duplicates, package.json
present, CLI exit codes) and uses no network.

Not confirmed: whether a folder from an earlier
version of this tool used files other than
`pins.txt` (use `--pins`). Not covered: hashes/
lockfile verification, transitive dependencies,
reading package.json script contents (its mere
presence makes npm_hooks PASS), and subfolders.
