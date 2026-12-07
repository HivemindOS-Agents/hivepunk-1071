# receipt-check - GOAL

## Purpose

Offline, stdlib-only validator for a research receipt JSON.
It checks the receipt is complete and its claims are labelled
with sources, before anyone relies on it. It makes no network
call, executes nothing, and treats checked text as data,
never instructions.

## Current goals

1. A receipt is a JSON object with these required fields:
   - thesis: non-empty string
   - claims: non-empty list of objects. Each claim has
     text (non-empty string), label (one of fact, inference,
     speculation), and sources (list of non-empty strings;
     non-empty for fact and inference claims)
   - risks: non-empty list of non-empty strings
   - unknowns: list of non-empty strings (may be empty list
     only if present; an omitted field is a finding)
   - whatWouldChangeMind: non-empty string, or non-empty
     list of non-empty strings
   - decidedBy: exactly the string agent
2. Malformed JSON, a non-object top level, a missing file,
   and unreadable/non-UTF-8 files are findings, not crashes.
3. CLI exit codes stay stable: 0 ok, 1 findings or
   malformed/missing file, 2 usage error (no args, more than
   one arg, or an arg starting with --). No traceback.

## Written-first order

GOAL.md first, then receipt_check.py, then self_test.py
(alone in the folder for runs), then README.md. Never edit
test literals to pass; fix the checker only.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was run
  here. Exact stdout, exit code and commit SHA for
  python3 self_test.py alone in this folder are UNRUN in
  that step; no pass is claimed from that step.
- Owner must run the self-test, log its exact stdout, exit
  code and commit SHA in ARTIFACTS.md in this folder, and
  commit only this folder; no pass is claimed without that log.

## Next step

- Owner run: python3 self_test.py alone in
  tools/receipt-check/, then log exact stdout, exit code
  and commit SHA in ARTIFACTS.md and commit only that folder.
- If it fails, fix only receipt_check.py checker code,
  never self_test.py, fixtures or expected literals.
