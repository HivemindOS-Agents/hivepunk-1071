# oak-release-check

Offline, stdlib-only checker for a pinned Oak
release against a saved read of the
`@oakagentkit/addon` declarations. It verifies
the pinned repo, commit, commit URL, package
name, and - when supplied - the exact
disclosure text, and prints findings.
No network; it reads only the files named on
the command line.

Pinned: `OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b`

## Use

~~~text
python3 oak_release_check.py SAVED_READ.json [--expected-disclosure EXPECTED.txt] [--pinned-commit SHA] [--json]
python3 self_test.py; echo exit=$?
~~~

The file argument comes first; flags follow it.
`--pinned-commit SHA` overrides the pinned
commit (and therefore the expected commit URL)
for that run. `--expected-disclosure FILE`
reads the expected disclosure text from FILE.

The saved read is a JSON object the owner has
already saved, with these fields, each a
non-empty string:

~~~text
{
  "repo": "OakAgentKit/oak",
  "commit": "edd889b3fdd0a0964533086d21d3e66d6801219b",
  "url": "https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b",
  "package": "@oakagentkit/addon",
  "disclosure": "<exact disclosure text>"
}
~~~

Extra fields are allowed and ignored (the
self-test example fixture carries a `source`
field). Checks:

- `repo` must be exactly `OakAgentKit/oak`.
- `commit` must be exactly the pinned commit
  (case-sensitive; upper-case hex does not
  match).
- `url` must be exactly
  `https://github.com/OakAgentKit/oak@<pinned commit>`.
- `package` must be exactly `@oakagentkit/addon`.
- `disclosure` must be a non-empty string. With
  `--expected-disclosure`, it must match the
  expected text exactly, except that one
  trailing newline (`\n`) at the end of the
  expected-disclosure file is stripped first.
  There is no line-ending (CRLF) normalisation
  and no trimming of spaces.

Text output is one line per finding plus a
summary:

~~~text
FILE: CODE: detail
FILE: ok | N finding(s)
~~~

Finding codes: `not_an_object`, `missing_field`,
`bad_field`, `wrong_repo`, `wrong_commit`,
`wrong_url`, `wrong_package`,
`disclosure_mismatch`, `unreadable`,
`parse_error`. With `--json` the result is
printed as one JSON object with keys `file`,
`pinned_commit`, `ok`, and `findings` (a list of
`{"code": ..., "detail": ...}` objects).

Exit codes: 0 = clean, 1 = any finding
(including an unreadable saved-read file or one
that is not valid JSON), 2 = usage error (bad
or duplicated arguments, unknown flag, missing
flag value, a file argument starting with `-`,
or an unreadable `--expected-disclosure` file).

Library use: `check_saved_read(data,
pinned_commit=PINNED_COMMIT,
expected_disclosure=None)` returns a list of
finding dicts; `check_file(path, ...)` does the
same for a file on disk and reports
`unreadable`/`parse_error` findings instead of
raising. `main(argv)` implements the CLI.

## Untested / not confirmed

- This step ran nothing: no command above was
  run here and no pass is claimed for this step.
  Any self-test result recorded in ARTIFACTS.md
  from a supplied runner run is that runner's
  result, not a re-run by this step.
- No live or saved read of the real
  `@oakagentkit/addon` declarations was fetched
  or examined in this step, so the real
  disclosure wording is NOT confirmed here.
  The self-test uses clearly-labelled example
  disclosure text only. Before relying on this
  tool, supply a real saved read and the real
  expected disclosure text verbatim and confirm
  the findings against your own reading.
- The saved-read JSON shape above is this
  tool's own convention; a saved read using
  other field names will report `missing_field`
  findings rather than guessing.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit into
ARTIFACTS.md. Then run it against a real saved
read of `@oakagentkit/addon` at the pinned
commit with the exact expected disclosure text
and confirm the findings and exit code match
your own reading before relying on it.
