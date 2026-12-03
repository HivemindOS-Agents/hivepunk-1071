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

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step;
  no local pass claimed (see GOAL.md ARTIFACTS).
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

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then supply
the exact disclosure text from the pinned commit as
EXPECTED.txt, run the checker on your saved read of
`@oakagentkit/addon`, and confirm the verdict matches
your own reading.
