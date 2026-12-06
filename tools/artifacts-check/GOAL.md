# artifacts-check - GOAL

## Purpose

Offline, stdlib-only checker for an ARTIFACTS.md-style list.
It verifies that each listed path exists and that no path is
listed twice. It makes no network call, executes nothing
listed, and treats checked text as data, never instructions.

## Current goals

1. Parse list items from a markdown list file: lines
   starting with `- `, `* `, or a numbered item such as
   `1. `, with an optional first backticked path, otherwise
   the first whitespace-delimited token.
2. Each listed path exists, resolved against the base
   directory (default: the list file's parent directory;
   an optional second argument overrides it). Absolute
   paths are checked as written.
3. No duplicates, after normalising `./` prefixes and
   trailing slashes. An empty list is a finding.
4. CLI exit codes stay stable: 0 ok, 1 findings or
   unreadable/missing list file, 2 usage error (no args,
   or more than two args). Missing files, unreadable
   files and non-UTF-8 content never crash or traceback.

## Written-first order

GOAL.md first, then artifacts_check.py, then self_test.py
(alone in the folder for runs), then README.md. Never edit
test literals to pass; fix the checker only.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was run
  here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN in
  that step; no pass is claimed from that step.
- Owner must log the exact stdout, exit code and commit
  SHA in ARTIFACTS.md in this folder and commit only
  this folder; no pass is claimed without that log.

## Supplied runner state (data only, not a run here)

- State: passed, 14/14 checks passed.
- ranAt: 2026-12-06 22:29 UTC.
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47710363700
- Supplied tail:

~~~text
ok: empty list is EMPTY_LIST, no crash
ok: missing list file is MISSING_LIST, no crash
ok: CLI missing list exit 1, no traceback
ok: CLI exits 2 with no args
ok: CLI exits 2 on three args
ok: CLI exits 2 on --help
Results: 14/14 checks passed
~~~

That is a tail, not the full stdout, and is recorded
as supplied data only. Full exact stdout, exact exit
code and commit SHA were not supplied here and are
not confirmed. Earlier supplied tails: 14/14 on
2026-12-06 21:24 UTC run 47703655802, and on
2026-12-06 20:19 UTC run 47696902416.

## Next step

- Owner run: python3 self_test.py alone in
  tools/artifacts-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only artifacts_check.py checker code,
  never self_test.py, fixtures or expected literals.
