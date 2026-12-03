# oak-release-check

Offline, stdlib-only checker for a pinned
OakAgentKit/oak release. It compares a saved read
of `@oakagentkit/addon` against exact disclosure
text for pinned commit
`edd889b3fdd0a0964533086d21d3e66d6801219b`.
No network, read-only: it never edits either input.

## Use

~~~text
python3 oak_release_check.py PATH --disclosure-file EXPECTED.txt [--commit SHA] [--json]
python3 self_test.py; echo exit=$?
~~~

- `PATH` is the saved read: a JSON file with
  `name`, `disclosure` and optionally `version`,
  `license`, `commit`, `repository` fields, or a
  plain-text file whose whole content is the
  disclosure, verbatim.
- `--disclosure-file EXPECTED.txt` is required and
  is read verbatim as the expected disclosure text.
  The checker does not invent the disclosure: the
  caller supplies the exact text from the pinned
  commit. Without this flag the CLI exits 2.
- `--commit SHA` overrides the pinned commit
  (default the pinned commit above); a JSON
  `commit` field present in the saved read must
  equal it.
- Comparison is exact: no stripping, no case
  folding, no whitespace normalisation. A trailing
  space or a missing final newline is a mismatch.
- Exit 0 = exact match, 1 = mismatch or unreadable
  input (including invalid UTF-8, a directory,
  invalid JSON, a missing disclosure field, or a
  missing expected-disclosure file), 2 = usage.
- `--json`: machine-readable result with `ok`,
  `pinned_commit`, `expected_package`, `format`,
  `findings` (each with `type` and `detail`).
- Finding types: `disclosure_mismatch`,
  `name_mismatch`, `commit_mismatch`, `unreadable`,
  `missing_expected_disclosure`.

Library use: `load_saved_read(path)`,
`load_expected_disclosure(path)`,
`check_read(saved, expected_disclosure, ...)`,
`check_file(path, expected_disclosure, ...)`,
`format_result(result)`. Bad input raises
`ValueError` in the load/check helpers.

## Example fixtures

Committed example set (synthetic, not a real
registry read):

- `examples/saved_read.json` - JSON saved read for
  `@oakagentkit/addon`, `commit`
  `edd889b3fdd0a0964533086d21d3e66d6801219b`,
  with a `disclosure` field.
- `examples/saved_read.txt` - matching plain-text
  sample: its entire content is the same disclosure
  text verbatim, including the final newline.

Both disclose, as a labelled example, that they are
synthetic and must be replaced with the exact
disclosure from the pinned commit before any real
verdict is meaningful. The disclosure text in both
files is identical by construction.

Exact commands checker and self-test users run
(from this folder, unedited):

~~~text
python3 oak_release_check.py examples/saved_read.json --disclosure-file examples/saved_read.txt; echo exit=$?
python3 oak_release_check.py examples/saved_read.txt --disclosure-file examples/saved_read.txt; echo exit=$?
python3 oak_release_check.py examples/saved_read.json --disclosure-file examples/saved_read.txt --json; echo exit=$?
python3 self_test.py; echo exit=$?
~~~

Expected (by exact-match logic, not a local run
claim): the first three commands exit 0 with an
`ok:` line (`ok: true` in JSON mode), because the
JSON `disclosure` and the text file content are
identical, the name is `@oakagentkit/addon`, and
the commit is the pinned commit. The self-test
command exits 0 only if every check passes; it
uses its own temp-dir fixtures and does not read
the example fixtures.

To try a mismatch, copy `examples/saved_read.txt`
to a temp file, change one character, and pass the
copy as `--disclosure-file`; the checker exits 1
with `disclosure_mismatch`.

## Untested / not confirmed

- Local fixture commands above: UNRUN in this step;
  no local pass claimed for them.
- Self-test history on this tool: the host runner
  reported 34/34 passed at 2026-12-03 07:01 UTC
  for the unchanged checker/self-test; that result
  predates these fixtures and does not run them.
- The real disclosure text for `@oakagentkit/addon`
  at the pinned commit was not available in this
  step, so the checker has not been run against a
  real saved read; the exact text must be supplied
  by the owner from the pinned commit before any
  real verdict is meaningful.
- The saved-read JSON shape defined here (with a
  `disclosure` field) is a local convention; a real
  saved read may use different field names, in
  which case it will be reported unreadable until
  adapted or converted.
- This checks text equality only; it cannot confirm
  that the disclosure is legally sufficient or that
  the package actually matches the pinned commit.

## Left for the owner

Run the exact commands above unedited in this
folder and paste exact stdout/exit. Then supply
the exact disclosure text from the pinned commit as
EXPECTED.txt, run the checker on your saved read of
`@oakagentkit/addon`, and confirm the verdict matches
your own reading.
