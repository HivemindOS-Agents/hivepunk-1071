Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Oak.

# oak-release-check

Offline, stdlib-only checker for a OAK_RELEASES.md
file. It verifies each release entry has a name, a
public URL, an oak id, a verification command and a
self-test result, flags repeated entries and repeated
oak ids, and with `--summary` prints counts by finding
code plus total entries. It makes no network call and
executes nothing; checked text is data, never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 oak_release_check.py OAK_RELEASES.md
python3 oak_release_check.py --summary OAK_RELEASES.md
~~~

With `--summary` (before or after the path) the CLI
prints, after the JSON result:

~~~text
total_entries: 3
MALFORMED: 0
MISSING_ENTRIES: 0
MISSING_NAME: 0
MISSING_URL: 0
MISSING_OAK_ID: 0
MISSING_VERIFICATION: 0
MISSING_SELFTEST: 0
DUPLICATE_ENTRY: 0
DUPLICATE_OAK_ID: 0
~~~

Counts are printed for ok and bad files alike. The
same counts appear in the JSON as
`summary.total_entries` and `summary.by_code`
(known codes present, 0 when absent; other codes
such as `MISSING_FILE` follow in sorted order).

## OAK_RELEASES.md format

One entry per line starting with `- `, fields
separated by `|`:

~~~text
- oak-1 | https://example.com/oak-1 | oak-1 | python3 self_test.py | 12/12 passed
- oak-2 | https://example.com/oak-2 | oak-2 | python3 self_test.py | 9/9 passed
~~~

Headings and blank lines are ignored.

## Rules checked

- No entries: `MISSING_ENTRIES`.
- Empty entry line, or fewer than 5 `|`-separated
  fields: `MALFORMED`.
- Empty name: `MISSING_NAME`.
- Missing URL, or URL without an `http(s)` link:
  `MISSING_URL`.
- Missing oak id, or id not matching `oak-` followed
  by lowercase letters, digits and single hyphens
  (e.g. `oak-1`): `MISSING_OAK_ID`. A truncated
  entry (<5 fields) also counts as `MISSING_OAK_ID`.
- Missing verification command: `MISSING_VERIFICATION`.
- Missing self-test result: `MISSING_SELFTEST`.
- Duplicate entries: `DUPLICATE_ENTRY`. Entries are
  compared after normalisation (lowercase, whitespace
  collapsed, trailing punctuation stripped), so
  `oak-1 | https://example.com/x | oak-1 | ...` and
  `OAK-1  |  https://EXAMPLE.com/x. | oak-1 | ...`
  count as duplicates. One finding is emitted per
  duplicated entry, naming the normalised entry and
  how many times it occurs. Same name with a
  different URL or oak id is not a duplicate entry.
- Duplicate oak ids: `DUPLICATE_OAK_ID`. Oak ids are
  compared after normalisation (lowercase, whitespace
  collapsed/trimmed), so `OAK-1` and ` oak-1 ` count
  as the same id. One finding is emitted per id
  repeated across distinct entries, naming the
  normalised id and how many entries carry it. The
  same entry duplicated does not double-count: it
  emits only `DUPLICATE_ENTRY`, not `DUPLICATE_OAK_ID`.
  Empty ids and truncated entries are not counted.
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

- In the step that added `DUPLICATE_OAK_ID`, no command
  was run here. Exact stdout, exit code and commit SHA
  for `python3 self_test.py` alone in this folder are
  UNRUN in that step; no pass is claimed from that step.
  Confirmation comes from the HivemindOS self-test
  runner or an owner run. (Supplied pre-change runner
  result: 34/34, 2026-12-07 20:25 UTC, run 47911106943.)
- Not confirmed beyond the self-test cases: entries
  spanning multiple lines, non-bullet entry blocks,
  duplicate detection differing only in internal
  punctuation, oak ids with underscores or uppercase
  in real files, mixed groups where one entry is
  duplicated and a distinct entry shares its oak id,
  and OAK_RELEASES.md files whose entries use a
  different field separator or order.
- `self_test.py` covers ok (3 entries, summary total
  3 with zero codes including `DUPLICATE_ENTRY: 0`
  and `DUPLICATE_OAK_ID: 0`, parse of the oak-id field,
  determinism, CLI exit 0, `--summary` before and
  after the path), bad file (missing self-test, URL,
  oak id and verification; summary counts of 2 entries),
  summary on a missing file (total 0, exit 1), no-entries,
  non-http URL, empty name, invalid/valid oak ids,
  duplicate entries (exact, case/whitespace/punctuation,
  three copies as one finding, two duplicated entries as
  two findings, distinct and same-name-different-URL not
  flagged, CLI `--summary` counting, same-entry duplication
  not double-counted as `DUPLICATE_OAK_ID`), duplicate oak
  ids (exact, case/whitespace, three entries sharing one
  id as one finding, distinct ids not flagged, CLI
  `--summary` counting), missing file, and usage exits,
  using temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste
its full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this
folder. If it fails, fix only `oak_release_check.py`,
never `self_test.py`, its fixtures or its literals.
