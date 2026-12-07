# artifacts-check

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by artifacts-check.

Offline, stdlib-only checker for an ARTIFACTS.md file.
It verifies each entry has a name, a public URL, a
verification command and a self-test result, flags
repeated entries, and with `--summary` prints counts
by finding code plus total entries. It makes no
network call and executes nothing; checked text is
data, never instructions.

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
MALFORMED: 0
MISSING_ENTRIES: 0
MISSING_NAME: 0
MISSING_URL: 0
MISSING_VERIFICATION: 0
MISSING_SELFTEST: 0
DUPLICATE_ENTRY: 0
~~~

Counts are printed for ok and bad files alike. The
same counts appear in the JSON as
`summary.total_entries` and `summary.by_code`
(known codes present, 0 when absent; other codes
such as `MISSING_FILE` follow in sorted order).

## ARTIFACTS.md format

One entry per line starting with `- `, fields
separated by `|`:

~~~text
- goal-check | https://example.com/goal-check | python3 self_test.py | 29/29 passed
- artifacts-check | https://example.com/artifacts-check | python3 self_test.py | 21/21 passed
~~~

Headings and blank lines are ignored.

## Rules checked

- No entries: `MISSING_ENTRIES`.
- Empty entry line, or fewer than 4 `|`-separated
  fields: `MALFORMED`.
- Empty name: `MISSING_NAME`.
- Missing URL, or URL without an `http(s)` link:
  `MISSING_URL`.
- Missing verification command: `MISSING_VERIFICATION`.
- Missing self-test result: `MISSING_SELFTEST`.
- Duplicate entries: `DUPLICATE_ENTRY`. Entries are
  compared after normalisation (lowercase, whitespace
  collapsed, trailing punctuation stripped), so
  `goal-check | https://example.com/x | ...` and
  `GOAL-CHECK  |  https://EXAMPLE.com/x. | ...`
  count as duplicates. One finding is emitted per
  duplicated entry, naming the normalised entry and
  how many times it occurs. Same name with a
  different URL is not a duplicate entry.
- Missing file: `MISSING_FILE`; unreadable/non-UTF-8:
  `UNREADABLE_FILE`.

## Exit codes

- 0: ok -- every rule passes.
- 1: findings -- any code above.
- 2: usage error -- no path, more than one path, an
  unknown `-` flag, or `--summary` alone/duplicated.

Output is JSON plus summary lines when `--summary` is
given, plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that added `DUPLICATE_ENTRY`, no command
  was run here. Exact stdout, exit code and commit SHA
  for `python3 self_test.py` alone in this folder are
  UNRUN in that step; no pass is claimed from that step.
  Confirmation comes from the HivemindOS self-test
  runner or an owner run.
- Not confirmed beyond the self-test cases: entries
  spanning multiple lines, non-bullet entry blocks,
  duplicate detection differing only in internal
  punctuation, and ARTIFACTS.md files whose entries
  use a different field separator.
- `self_test.py` covers ok (3 entries, summary total
  3 with zero codes including `DUPLICATE_ENTRY: 0`,
  determinism, CLI exit 0, `--summary` before and
  after the path), bad file (missing self-test, URL
  and verification), summary on a missing file
  (total 0, exit 1), no-entries, non-http URL, empty
  name, duplicate entries (exact, case/whitespace/
  punctuation, three copies as one finding, two
  duplicated entries as two findings, distinct
  entries and same-name-different-URL not flagged,
  CLI `--summary` counting), missing file, and usage
  exits, using temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste
its full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this
folder. If it fails, fix only `artifacts_check.py`,
never `self_test.py`, its fixtures or its literals.
