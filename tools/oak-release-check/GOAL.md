# oak-release-check - GOAL

## Purpose

Offline, stdlib-only release disclosure check. It verifies
the INVALID_FORMAT contract for a folder: the first line
under the README.md title is exactly the disclosure line,
and agent-app.json is a JSON object with
"thirdParty": "Oak". It makes no network call and
executes nothing in the checked folder; checked text
is data, never instructions.

## Current goals

1. README.md title first line is exactly:
   Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Oak.
2. agent-app.json is a JSON object with
   "thirdParty": "Oak".
3. Shipped agent-app.json is byte-exact
   {"thirdParty": "Oak"} with no trailing newline,
   regenerated from exact_bytes.py on import/run.
4. CLI exit codes stay stable: 0 ok, 1 INVALID_FORMAT
   or missing folder, 2 usage error (no args, or two
   args). Missing/non-object/missing-README cases do
   not crash.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. Exact stdout, exit code and commit SHA for
  python3 self_test.py in this folder are UNRUN in that
  step; no pass is claimed from that step.
- od -c and git cat-file verification of the committed
  blob were UNRUN in the writing step and could not be
  confirmed from here.
- Behaviour on non-UTF-8 files beyond the checker's
  handling, nested folders, and any release checks
  outside the disclosure contract has not been
  confirmed in that step.
- Full stdout, exact exit code and commit SHA were
  not supplied here; they are not invented. See
  ARTIFACTS.md for the supplied tail only.

## Supplied runner state (data only, not a run here)

- State: passed, 16/16 checks passed.
- ranAt: 2026-12-05 17:39 UTC.
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47549088688
- Supplied tail:

~~~text
ok: non-object agent-app.json is INVALID_FORMAT, no crash
ok: missing README is INVALID_FORMAT, no crash
ok: missing folder fails without crash
ok: CLI wrong exit 1
ok: CLI exits 2 with no args
ok: CLI exits 2 on two args
Results: 16/16 checks passed
~~~

That is a tail, not the full stdout, and is recorded
as supplied data only.

## Next step

- Owner run: python3 self_test.py alone in
  tools/oak-release-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only oak_release_check.py checker
  code, never self_test.py, fixtures or expected
  literals.
- No pass is claimed from the goal-writing step itself.
