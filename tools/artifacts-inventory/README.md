Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# artifacts-inventory

opportunity: none

Stdlib-only, offline scanner for the audit artifacts expected in
each `tools/*/` folder of a repo. For every direct subfolder of
`<root>/tools/` it reports:

- `self_test.py` present
- `README.md` present and its first line is exactly the Oak
  disclosure line above (a README that cannot be read as UTF-8,
  an empty README, or a `README.md` directory is reported
  malformed / missing-disclosure)
- `SELFTEST_OUTPUT.md` present

Nothing found is executed; file contents are treated as data.

## Usage

~~~sh
python3 artifacts_inventory.py
python3 artifacts_inventory.py --root /path/to/repo
python3 artifacts_inventory.py --root /path/to/repo --json
python3 self_test.py
~~~

`--root` defaults to the current working directory.

## Exit codes

- `0` — clean: every `tools/*/` folder has all three artifacts
  and the README first line matches.
- `1` — findings: at least one folder is missing/malformed an
  artifact or disclosure, or there is no `tools/` directory /
  no tool folders.
- `2` — usage error: bad arguments, or `--root` is not a directory.

## Self-test

`self_test.py` builds temp fixture repos only (complete,
missing test, missing disclosure, malformed empty/binary
README, missing README/output, clean repo, empty and missing
`tools/`) and checks the `scan()` API, text output, `--json`
agreement, default-root behaviour, and usage exit codes.
No pass is claimed from the writing step; the host runner
writes `SELFTEST_OUTPUT.md` after commit.

## Untested

- Untested beyond temp fixture repos until the host runner logs fresh output.
- Only direct subfolders of `tools/` are scanned; nested tools and symlinked folders follow normal `pathlib` behaviour.
- Disclosure check is an exact first-line string match (no stripping beyond line splitting); a leading BOM or blank line counts as missing disclosure.
