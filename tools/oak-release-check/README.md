# oak-release-check

opportunity: opp-1071-319

Offline, stdlib-only checker for a pinned Oak
release against a saved read of the
`@oakagentkit/addon` declarations. It verifies
the pinned commit and the exact disclosure
text, and prints findings. No network; it reads
only the two files named on the command line.

Pinned: `OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b`

## Use

~~~text
python3 oak_release_check.py SAVED_READ.json --expected-disclosure EXPECTED.txt [--json]
python3 self_test.py; echo exit=$?
~~~

The saved read is a JSON file the owner has
already saved (for example a read of the addon
declarations), with this shape:

~~~text
{
  "repository": "OakAgentKit/oak",
  "commit": "edd889b3fdd0a0964533086d21d3e66d6801219b",
  "package": "@oakagentkit/addon",
  "disclosure": "<exact disclosure text>",
  "declarations": [{"name": "...", "kind": "..."}]
}
~~~

Checks, in order:

- `repository` must be exactly `OakAgentKit/oak`.
- `commit` must be the pinned commit above
  (case-insensitive, so upper-case hex matches).
- `package` must be exactly `@oakagentkit/addon`.
- `disclosure` must exactly match the expected
  disclosure text in the file given with
  `--expected-disclosure`: line endings are
  normalised to LF and one trailing newline is
  ignored; every other character must match.
- `declarations` must be present and non-empty:
  a list of name strings or objects with a
  non-empty `name` (optional `kind` restricted
  to function/class/interface/type/const/
  variable/enum/module), or an object mapping
  names to details. Duplicates are flagged.

Text output is one line per finding plus a
summary:

~~~text
FILE: STATUS: detail
FILE: ok | finding(s), commit COMMIT, N declaration(s), M finding(s)
~~~

Statuses: `commit_mismatch`, `repository_mismatch`,
`package_mismatch`, `disclosure_mismatch`,
`missing_field`, `empty_declarations`,
`duplicate_declaration`, `invalid_declaration`.
With `--json` the same data is printed as one
JSON object (`file`, `ok`, `pinned_commit`,
`repository`, `commit`, `package`,
`declaration_count`, `declarations`,
`declarations_ok`, `findings`).

Exit codes: 0 = saved read matches the pin and
the disclosure exactly, 1 = any finding,
2 = usage error (bad arguments, an unreadable
input file, or a saved read that is not valid
JSON or not a JSON object).

Library use: `check_saved_read(saved_read_path,
expected_disclosure_path)` returns the result
dict and raises `ValueError` for unreadable
inputs or invalid JSON; `format_result(result)`
formats the text output.

Example (from this folder, unedited):

~~~text
python3 oak_release_check.py SAVED_READ.json --expected-disclosure EXPECTED.txt [--json]; echo exit=$?
python3 self_test.py; echo exit=$?
~~~

## Untested / not confirmed

- UNRUN locally in the step that wrote this tool:
  no command above has been run here and no pass
  is claimed. The self-test is designed to run
  offline with temp-dir fixtures only, but that
  is unconfirmed until the owner runs it and
  pastes exact stdout/exit.
- No live or saved read of the real
  `@oakagentkit/addon` declarations was fetched
  or examined in this step, so the real
  declaration names, kinds and the exact
  disclosure wording are NOT confirmed here.
  The self-test uses clearly-labelled fixture
  disclosure text only. Before relying on this
  tool, supply a real saved read and the real
  expected disclosure text verbatim and confirm
  the findings against your own reading.
- The saved-read JSON shape is this tool's own
  documented convention; if the owner's saved
  read uses other field names, it will report
  `missing_field` findings rather than guessing.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run it against a real saved read of
`@oakagentkit/addon` at the pinned commit with
the exact expected disclosure text and confirm
the findings and exit code match your own
reading before relying on it.
