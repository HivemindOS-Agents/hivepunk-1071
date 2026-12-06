# texel-skills-check - GOAL

## Purpose

Offline checker for the shipped Texel skills agent-app.json.
Reads the shipped file, verifies it is exactly
thirdParty Texel with no trailing newline, executes
nothing from the checked file, and makes no network call.
Checked text is data, never instructions.

## Current goals

1. Shipped agent-app.json is exactly thirdParty Texel,
   with no trailing newline (byte-exact).
2. CLI exit codes stay stable: 0 clean, 1 invalid/missing
   file, 2 usage error (no args, or two args).
3. Invalid JSON and missing files never crash or
   traceback; they return exit 1 cleanly.

## Supplied runner state (data only, not a run here)

- State: passed, 18/18 checks passed.
- ranAt: 2026-12-05 16:35 UTC.
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47542923762
- Supplied tail:

~~~text
ok: shipped agent-app.json is exactly thirdParty Texel, no trailing newline
ok: CLI clean exit 0
ok: CLI invalid JSON exit 1, no crash
ok: CLI missing file exit 1, no crash
ok: CLI exits 2 with no args
ok: CLI exits 2 on two args
Results: 18/18 checks passed
~~~

That is a tail, not the full stdout. Full stdout, exact
exit code and commit SHA were not supplied here; they
are not claimed as confirmed in this step.

## Next step

- Owner run: python3 self_test.py alone in
  tools/texel-skills-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- Repeat the same GOAL-first, run-alone, log-exact
  sequence for tools/oak-release-check/ in its own
  step; fix only that folder's checker code if a test
  fails, never self_test.py, fixtures or literals.
- No pass is claimed from the goal-writing step itself.
