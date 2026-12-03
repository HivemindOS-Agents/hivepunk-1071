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

Start with SUMMARY.md for a plain-language reading:
disclosure is UNKNOWN until the owner reads the
pinned commit, the checker and --check-provenance
commands, the supplied 49/49 result, and that
direct runs are still UNRUN.

## Use

~~~text
python3 oak_release_check.py SAVED_READ.json [--expected-disclosure EXPECTED.txt] [--pinned-commit SHA] [--check-provenance] [--json]
python3 oak_release_check.py saved_read_example.json --json
python3 oak_release_check.py saved_read_real.json --json
python3 oak_release_check.py saved_read_real.json --check-provenance --json
python3 oak_release_check.py saved_read_known.json --check-provenance --json
python3 self_test.py; echo exit=$?
~~~

The file argument comes first; flags follow it.
`--pinned-commit SHA` overrides the pinned
commit (and therefore the expected commit URL)
for that run. `--expected-disclosure FILE`
reads the expected disclosure text from FILE.
`--check-provenance` validates the saved read's
`_provenance` object (below); duplicating
`--check-provenance` or `--json` is a usage
error (exit 2).

`saved_read_example.json` in this folder is a
standalone fixture matching the current
checker schema (see below), pinned to
`edd889b3fdd0a0964533086d21d3e66d6801219b`.
Its disclosure is clearly-labelled example
text, not the real disclosure. The self-test
checks the checker against that in-folder
file, a wrong-commit variant, CLI
`--json` on that file, and `--check-provenance`
cases.

`saved_read_real.json` in this folder is the
real saved-read fixture for `@oakagentkit/addon`
at that pinned commit. Every value is recorded
with its source in its `_provenance` field
(extra fields are ignored by the checker).
Repo, commit, url and package come from the
pinned URL/name in the task; disclosure and
the package files at the pinned commit are
`UNKNOWN`, because a web lookup in the step
that last updated it found/confirmed no exact
disclosure text from here, so no exact text is
claimed. What was missing (exact disclosure
text + verified source URL) is stated in its
`_provenance`. The owner must read the pinned
commit's public package files and complete
it, or keep `UNKNOWN`.

`saved_read_known.json` in this folder is a
clearly-labelled EXAMPLE saved-read with a
known/sourced disclosure - it is NOT the real
pinned fixture. Its disclosure is the example
text `EXAMPLE ONLY: unofficial checker example
disclosure text.` sourced from
`saved_read_example.json` in this folder, with
complete `_provenance` (value/source/status,
values matching top-level). Contrast:

- `saved_read_known.json` (example-sourced
  disclosure): `--check-provenance --json`
  is expected to exit 0 with `ok=true`. This
  only proves the checker accepts a complete
  provenance example; it claims nothing about
  the real disclosure at the pinned commit.
- `saved_read_real.json` (disclosure
  UNKNOWN): `--check-provenance --json` is
  expected to exit 1 with `disclosure_unknown`
  until the owner reads the pinned commit's
  public package files.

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

With `--check-provenance`, `_provenance` must
be an object with an entry for each of
`repo`, `commit`, `url`, `package`,
`disclosure`, each an object with non-empty
string `value`, `source` and `status`, and
each `value` must match the top-level field.
A disclosure of `UNKNOWN` (top-level or in
provenance `value`/`status`) is explicitly
flagged as `disclosure_unknown` - this is
expected to fire on saved_read_real.json
until its disclosure is completed from the
pinned commit, so that command exits 1.

Text output is one line per finding plus a
summary. Finding codes: `not_an_object`,
`missing_field`, `bad_field`, `wrong_repo`,
`wrong_commit`, `wrong_url`, `wrong_package`,
`disclosure_mismatch`, `unreadable`,
`parse_error`, plus provenance codes with
`--check-provenance`: `missing_provenance`,
`bad_provenance`, `missing_provenance_field`,
`bad_provenance_field`, `provenance_mismatch`,
`disclosure_unknown`. With `--json` the result
is one JSON object with keys `file`,
`pinned_commit`, `ok`, and `findings`.

Exit codes: 0 = clean, 1 = any finding
(including unreadable / not-valid-JSON saved
read, and `disclosure_unknown` under
`--check-provenance`), 2 = usage error.

Library use: `check_saved_read(data,
pinned_commit=PINNED_COMMIT,
expected_disclosure=None, check_provenance_flag=False)`,
`check_file(path, ...)`, `check_provenance(data)`,
and `main(argv)` is the CLI.

## Untested / not confirmed

- This step ran nothing: no command above was
  run here and no pass is claimed for this
  step. See SUMMARY.md and ARTIFACTS.md for
  the supplied runner records (including the
  49/49 run 47158776657 at 2026-12-03 17:08 UTC)
  and the UNRUN direct runs. In particular
  exact full stdout/exit for `python3 self_test.py`,
  `python3 oak_release_check.py saved_read_known.json --check-provenance --json` and
  `python3 oak_release_check.py saved_read_real.json --check-provenance --json`
  are UNRUN and not recorded from this step.
- No real saved read of `@oakagentkit/addon`
  at the pinned commit was fetched or
  examined here, so the real disclosure
  wording is NOT confirmed here; it is
  `UNKNOWN` in saved_read_real.json.
  saved_read_known.json is example-sourced
  only and does not confirm the real wording.

## Left for the owner

Read the pinned commit's public package files,
complete saved_read_real.json with the exact
disclosure text and its source URL (or keep
`UNKNOWN`), run `python3 self_test.py; echo exit=$?`
unedited, `python3 oak_release_check.py saved_read_known.json --check-provenance --json`,
`python3 oak_release_check.py saved_read_real.json --json`
and `python3 oak_release_check.py saved_read_real.json --check-provenance --json`
in this folder, paste exact stdout/exit into
ARTIFACTS.md (including run 47158776657), and update SUMMARY.md/GOAL.md.
