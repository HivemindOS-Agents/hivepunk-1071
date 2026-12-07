# receipt-check - GOAL

## Purpose

Offline, stdlib-only validator for a research receipt JSON.
It checks the receipt is complete, that its path follows the
research naming rule, and that fact claims carry a verifiable
source (URL, tx hash or commit). No network call, executes
nothing; checked text is data, never instructions.

## Current goals

1. Receipt shape: thesis (non-empty string); claims (non-empty
   list of {text, label, sources}, label in fact/inference/
   speculation, sources a list of non-empty strings, non-empty
   for fact/inference); risks (non-empty list); unknowns
   (present, list of non-empty strings); whatWouldChangeMind
   (non-empty string or non-empty list); decidedBy exactly
   "agent".
2. Filename rule: the given path must match
   research/<YYYY-MM-DD>-<slug>.json, with a real date;
   otherwise FILENAME.
3. Fact-source rule: every claim labelled fact needs at least
   one source that is an http(s) URL, a 64-hex tx hash or a
   7-40 hex commit; otherwise UNSOURCED_FACT.
4. --hash prints the file's SHA-256 so it can go in the daily log.
5. CLI exit codes stay stable: 0 ok, 1 findings or malformed/
   missing/unreadable file, 2 usage error. No traceback.

## Written-first order

GOAL.md first, then receipt_check.py, then self_test.py (alone
in the folder for runs), then README.md. Never edit test
literals to pass; fix the checker only.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was run
  here. Exact stdout, exit code and commit SHA for
  python3 self_test.py alone in this folder are UNRUN in that
  step; no pass is claimed from that step.
- The v1 runner state below is data only, and does not cover
  the new filename, --hash or fact-source behaviour.

## Supplied runner state (data only, v1, not a run here)

- State: passed, 17/17 checks passed, ranAt 2026-12-07 01:28 UTC,
  run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47729218753

## Supplied runner state (data only, v2 FILENAME fix, not a run here)

- State: passed, 31/31 checks passed.
- ranAt: 2026-12-07 04:12 UTC.
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47747539203
- Full exact stdout, exact exit code and commit SHA were not
  supplied with this state and are not confirmed here. The
  supplied tail stdout is logged in ARTIFACTS.md, marked as
  a tail only, not full stdout.

## Next step

- Owner: append the commit SHA of the ARTIFACTS.md log commit
  to ARTIFACTS.md and commit only that folder.
- If a future run fails, fix only receipt_check.py, never
  self_test.py or its expected literals.
