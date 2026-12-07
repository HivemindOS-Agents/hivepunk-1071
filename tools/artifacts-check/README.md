# artifacts-check

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by artifacts-check.

Offline, stdlib-only checker for ARTIFACTS.md files.
It verifies each entry has a name, a public URL, a
verification command and a self-test result, and with
`--summary` prints counts by finding code plus total
entries. It makes no network call and executes nothing;
checked text is data, never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 artifacts_check.py ARTIFACTS.md
python3 artifacts_check.py --summary ARTIFACTS.md
~~~

With `--summary` (before or after the path) the CLI
prints, after the JSON result:

~~~text
total_entries: 3
MALFORMED: 1
MISSING_URL: 1
BAD_URL: 0
MISSING_VERIFICATION: 1
MISSING_SELFTEST: 0
~~~

Counts are printed for ok and bad files alike, so a
failing file still shows how far it got. The same
counts appear in the JSON as `summary.total_entries`
and `summary.by_code` (known codes present, 0 when
absent; other codes such as `MISSING_FILE` follow in
sorted order). `total_entries` is the number of
entries parsed.

## ARTIFACTS.md format

Entries start with `- ` and continue with indented
`Label: value` lines:

~~~text
- alpha
  Name: alpha
  URL: https://example.com/alpha
  Verification: python3 self_test.py
  Self-test: passed 19/19
~~~

The entry title is the name unless a `Name:` field is
given. Labels: `Name`, `URL` / `Public URL`,
`Verification` / `Verification Command`, `Self-test` /
`Result` and similar. The URL must start with
`http://` or `https://`. The self-test value must
contain `passed`, `failed`, `ok` or `fail`.

## Rules checked

- Nameless entry, unrecognised continuation line,
  self-test value without a pass/fail word, or no
  entries at all: `MALFORMED`.
- Missing URL: `MISSING_URL`. Non-http(s) URL:
  `BAD_URL`.
- Missing verification command:
  `MISSING_VERIFICATION`.
- Missing self-test result: `MISSING_SELFTEST`.
- Missing file: `MISSING_FILE`; unreadable/non-UTF-8:
  `UNREADABLE_FILE`.

## Exit codes

- 0: ok -- every entry passes all checks.
- 1: findings -- any code above.
- 2: usage error -- no path, more than one path, an
  unknown `-` flag, or `--summary` alone/duplicated.

Output is JSON plus summary lines when `--summary` is
given, plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that added `--summary`, no command was
  run here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
  Confirmation comes from the HivemindOS self-test
  runner or an owner run.
- Not confirmed beyond the self-test cases: duplicate
  labels on one entry, very large entry lists, and
  entries whose fields use labels outside the known
  set beyond the unrecognised-line case.
- `self_test.py` covers ok (2 entries, summary total
  2 with zero counts, determinism, CLI exit 0,
  `--summary` before and after the path), bad file
  (missing URL, missing verification, malformed
  result; summary counts 1/1/1 of 3), summary on a
  missing file (total 0, exit 1), nameless entry,
  bad URL, missing self-test, no entries, and usage
  exits, using temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste
its full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this
folder. If it fails, fix only `artifacts_check.py`,
never `self_test.py`, its fixtures or its literals.
