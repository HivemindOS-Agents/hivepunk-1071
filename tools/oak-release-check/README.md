# oak-release-check

Offline, stdlib-only checker of a pinned OakAgentKit/oak
release against a saved read of @oakagentkit/addon. It
checks the saved read's package, repo, commit, version and
disclosure against the pinned commit
edd889b3fdd0a0964533086d21d3e66d6801219b and prints the
disclosure text verbatim (never paraphrased). No network,
it never fetches or publishes anything; it only reads the
file you pass.

## Use

~~~text
python3 oak_release_check.py examples/saved_read.txt
python3 oak_release_check.py PATH [--expect-disclosure TEXT] [--json]
python3 self_test.py; echo exit=$?
~~~

Saved-read format: one key=value per line (# comments and
blank lines allowed):

~~~text
package=@oakagentkit/addon
repo=https://github.com/OakAgentKit/oak
commit=edd889b3fdd0a0964533086d21d3e66d6801219b
version=<non-empty>
disclosure=<exact disclosure text>
~~~

- Exit 0 = verdict MATCH, 1 = MISMATCH/invalid read,
  2 = usage error.
- `--expect-disclosure TEXT`: additionally requires the
  saved disclosure to equal TEXT character-for-character.
  Without it, the disclosure is still printed verbatim in
  the output (`disclosure: ...` line / JSON field).
- `--json`: machine-readable result with per-check detail.

Library use: `check_text(text, expected_disclosure=None)`,
`check_file(path, ...)`, `parse_saved_read(text)`.

## Untested / not confirmed

- Local runs: UNRUN in this step; no local pass claimed
  (see GOAL.md ARTIFACTS section). Supplied runner record:
  state=passed, 2026-12-03 02:40 UTC, run 47021592580,
  'Results: 25/25 checks passed' - runner output tail only,
  not a local run; full stdout and numeric exit=$? were
  not supplied and are not invented. Earlier runner record
  2026-12-03 00:45 UTC, run 47005862497, 27/27 was also
  a runner record, not a local run.
- Checker on examples/saved_read.txt: UNRUN locally. The
  file as supplied in this step has no disclosure line, so
  by the required-keys logic the expected verdict is
  MISMATCH (missing disclosure) - not yet confirmed by
  an actual run; the owner run will confirm it.
- The true upstream disclosure wording for
  @oakagentkit/addon was not fetched or confirmed here
  (offline by design); pass the exact text you saved via
  `--expect-disclosure` if you have it from your own read.
- Live npm/GitHub state, other packages, and other Oak
  commits are UNTESTED / out of scope.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` and
`python3 oak_release_check.py examples/saved_read.txt; echo exit=$?`
unedited in this folder and paste exact stdout/exit. If a
run fails, fix oak_release_check.py only (never self_test.py
or fixtures), rerun, and record the new output.
