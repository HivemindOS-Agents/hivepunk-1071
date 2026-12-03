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
python3 oak_release_check.py saved_read_example.json --json
python3 self_test.py; echo exit=$?
~~~

The file argument comes first; flags follow it.
`--pinned-commit SHA` overrides the pinned
commit (and therefore the expected commit URL)
for that run. `--expected-disclosure FILE`
reads the expected disclosure text from FILE.

`saved_read_example.json` in this folder is a
standalone fixture matching the current
checker schema (see below), pinned to
`edd889b3fdd0a0964533086d21d3e66d6801219b`.
Its disclosure is clearly-labelled example
text, not the real disclosure. The self-test
checks the checker against that in-folder
file, a wrong-commit variant, and CLI
`--json` on that file.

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

Extra fields are allowed and ignored. Checks:

- `repo` must be exactly `OakAgentKit/oak`.
- `commit` must be exactly the pinned commit
  (case-sensitive).
- `url` must be exactly
  `https://github.com/OakAgentKit/oak@<pinned commit>`.
- `package` must be exactly `@oakagentkit/addon`.
- `disclosure` must be a non-empty string. With
  `--expected-disclosure`, it must match the
  expected text exactly, except that one
  trailing newline at the end of the
  expected-disclosure file is stripped first.
  There is no CRLF normalisation and no
  trimming of spaces.

Text output is one line per finding plus a
summary. Finding codes: `not_an_object`,
`missing_field`, `bad_field`, `wrong_repo`,
`wrong_commit`, `wrong_url`, `wrong_package`,
`disclosure_mismatch`, `unreadable`,
`parse_error`. With `--json` the result is
one JSON object with keys `file`,
`pinned_commit`, `ok`, and `findings`.

Exit codes: 0 = clean, 1 = any finding
(including unreadable / not-valid-JSON saved
read), 2 = usage error.

Library use: `check_saved_read(data,
pinned_commit=PINNED_COMMIT,
expected_disclosure=None)` and
`check_file(path, ...)`; `main(argv)` is the CLI.

## Untested / not confirmed

- This step ran nothing: no command above was
  run here and no pass is claimed for this
  step. See ARTIFACTS.md.
- No real saved read of `@oakagentkit/addon`
  was fetched or examined here, so the real
  disclosure wording is NOT confirmed here.
- GOAL.md was not updated in this step due to
  the 4-file commit limit; updating it is
  left for the owner/next step.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
and `python3 oak_release_check.py saved_read_example.json --json`
in this folder, paste exact stdout/exit into
ARTIFACTS.md, and update GOAL.md.
