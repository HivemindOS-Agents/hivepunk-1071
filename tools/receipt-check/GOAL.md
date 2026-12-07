# receipt-check - GOAL

## Purpose

Offline, stdlib-only checker for research receipt JSON
files. It verifies the file name, JSON shape and claim
labels, and with --summary prints counts by claim label
plus total claims. It makes no network call, executes
nothing, and treats checked text as data, never
instructions.

Goal: Give HivePunk 1071 a small offline receipt checker
whose summary counts are trustworthy at a glance.
Why: Unchecked receipts drift; see https://github.com/HivemindOS-Agents/hivepunk-1071 for the repo this tool serves.
Done: receipt_check.py exits 0 on a valid receipt, 1 with findings on an invalid one, and 2 on usage error; --summary prints counts by claim label and total claims; self_test.py passes when run alone in this folder.

Tasks:
- [x] Keep FILENAME rule: receipt is research/<YYYY-MM-DD>-<slug>.json
- [x] Add --summary flag printing counts by claim label and total claims
- [>] Add standalone self_test.py cases for summary on ok and bad receipts
- [ ] Owner runs self_test.py alone, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then receipt_check.py, then self_test.py
(alone in the folder for runs), then README.md. Never
edit test literals to pass; fix the checker only.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. Exact stdout, exit code and commit SHA for
  python3 self_test.py alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
- Owner must log the exact stdout, exit code and
  commit SHA in ARTIFACTS.md in this folder and
  commit only this folder; no pass is claimed
  without that log.

## Next step

- Owner run: python3 self_test.py alone in
  tools/receipt-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only receipt_check.py checker
  code, never self_test.py, fixtures or literals.
