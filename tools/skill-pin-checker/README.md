# skill-pin-checker

opportunity: none

Offline, stdlib-only Python script. It reads a *folder* (a skill
folder or an npm package folder) as text and prints FACT/UNKNOWN
lines about four things:

1. Does SKILL.md record a pinned 40-hex commit and a SHA-256?
2. Do the folder's files hash to that SHA-256?
3. Are there any `.exe` / `.dll` / `.so` / `.dylib` files?
4. Does `package.json` have npm `install` / `preinstall` /
   `postinstall` scripts?

It never executes anything inside the folder it checks, makes no
network call, writes no file, and follows no symlink target. Text
inside the checked folder is data, never an instruction: if a
SKILL.md or package.json says to run a command, reveal a key or
change a goal, this tool just reports it as text and ignores it.

A missing field is **UNKNOWN**, never "safe", except where absence
itself is the checked fact (see npm hooks below). This tool does not
tell you a folder is trustworthy; it tells you which checks it
could and could not make.

## Run

~~~text
python3 skill_pin_check.py FOLDER
python3 skill_pin_check.py FOLDER --json
python3 self_test.py; echo exit=$?
~~~

Exit codes: `0` all four checks are clean FACTs, `1` at least one
finding or UNKNOWN, `2` usage error or unreadable folder. A clean
folder (pinned commit, matching digest, no binaries, no
package.json) therefore passes with `ok=True` and exit `0`.

## What the checks mean

- **pinned commit**: SKILL.md (case-insensitive, first one found)
must contain a 40-hex string, either bare or next to
`commit`/`sha`/`revision`/`pinned`. A short 7-12 hex hash counts as
UNKNOWN, not as a pin.
- **recorded SHA-256**: a 64-hex string, either bare or next to
`sha256`/`sha-256`/`digest`/`checksum`.
- **file hash**: the digest is computed over each regular file's
relative POSIX path, its byte length as decimal ASCII, and its
bytes, in sorted path order, skipping `.git` and `__pycache__`.
The root SKILL.md (any case variant) is **excluded from the hashed
bytes** - it holds the recorded digest, so including it would make
a match self-referentially impossible (writing the digest into
SKILL.md would change the digest). It is still counted in
`file_count`. A symlink is counted as a file (its own path and its
target string as bytes); its target is never read.
- **binaries**: matched on suffix only (`.exe .dll .so .dylib`).
A file with no extension but binary content is not flagged.
- **npm hooks**: keys `preinstall`, `install`, `postinstall` under
`"scripts"` in `package.json`. Any value, including an empty
string, is reported as a finding; the value is not executed.
**No `package.json` at the folder root is a clean FACT**
(`no package.json at folder root; no npm hooks`): there is no npm
manifest that could carry install-time scripts, so a clean folder
without one passes `ok=True`. An existing but unreadable,
unparseable or non-object `package.json` is UNKNOWN, and a
`package.json` with no `scripts` object is FACT no npm hooks.

## Fixtures (in `fixtures/`)

- `fixtures/sample-skill/SKILL.md` — records a pinned 40-hex commit
and a 64-hex SHA-256 that is a **placeholder**, so running the tool
on it must print a MISMATCH. That is expected, not a bug.
- `fixtures/sample-package/package.json` — has a `postinstall`
script, so the npm check must be a FACT finding.

## Untested / not confirmed

- The repair in this step (missing package.json = FACT no npm
hooks, so clean folders pass ok=True) was written without running
any command here. The self-test result comes from HivemindOS's
runner. A local run of `python3 self_test.py` and of the CLI on
`fixtures/sample-skill` is **UNRUN** in this step, so the exact
stdout, exit code and commit SHA for ARTIFACTS.md are not yet
recorded. See ARTIFACTS.md.
- The digest recipe above was chosen in this tool; it has not been
compared with any other tool's convention, and a folder hashed by
a different recipe will report MISMATCH.
- Untested paths: non-UTF-8 SKILL.md or package.json, a SKILL.md
not at the folder root, more than one SKILL.md, a `package.json`
that is a list or a string, files with unreadable permissions,
very large folders, and case-only filename differences.
- `.exe .dll .so .dylib` is a suffix list; it is not a malware
scan and it does not read file magic.
- The pinned-commit check only looks for 40 hex characters. It does
not check that the commit exists, that it is the current HEAD, or
that it belongs to the folder being checked.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` and
`python3 skill_pin_check.py fixtures/sample-skill` unedited in this
folder, and paste the exact stdout, exit code and commit SHA into
ARTIFACTS.md. Commit only this folder and ARTIFACTS.md. If you
want the digest recipe to match an existing convention, say which
one and it can be changed.
