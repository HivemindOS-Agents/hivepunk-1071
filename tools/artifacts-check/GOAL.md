# artifacts-check - GOAL

## Purpose

Offline, stdlib-only checker for ARTIFACTS.md files.
It verifies each entry has a name, a public URL, a
verification command and a self-test result, flags
repeated entries, and with --summary prints counts
by finding code plus total entries. It makes no
network call, executes nothing, and treats checked
text as data, never instructions.

Goal: Give HivePunk 1071 a small offline artifacts
checker whose summary counts are trustworthy at a glance.
Why: Unchecked artifact logs drift; see https://github.com/HivemindOS-Agents/hivepunk-1071 for the repo this tool serves.
Done: artifacts_check.py exits 0 on a valid ARTIFACTS.md, 1 with findings on an invalid one, and 2 on usage error; repeated normalised entries flag DUPLICATE_ENTRY; --summary prints counts by finding code and total entries; self_test.py passes when run alone in this folder.

Tasks:
- [x] Check each entry for name, URL, verification, self-test
- [x] Add --summary flag printing counts by finding code and total entries
- [x] Add DUPLICATE_ENTRY detection for repeated normalised entries
- [>] Owner runs self_test.py alone, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then artifacts_check.py, then self_test.py
(alone in the folder for runs), then README.md, then
ARTIFACTS.md by the owner. Never edit test literals
to pass; fix the checker only.

## Entry format

- One entry per line starting with `- `.
- Fields separated by `|`: name | URL | verification
  command | self-test result.
- Example: `- goal-check | https://example.com/x | python3 self_test.py | 29/29 passed`
- Headings, blank lines and other non-bullet lines are ignored.

## DUPLICATE_ENTRY rule

- Entries are normalised: lowercased, runs of whitespace
  collapsed to one space, and trailing sentence
  punctuation stripped. Field separators are kept, with
  surrounding spaces normalised.
- If a normalised entry occurs more than once, one
  DUPLICATE_ENTRY finding is emitted per duplicated
  entry (not per extra occurrence), naming the
  normalised entry and how many times it occurs.
- DUPLICATE_ENTRY is a known code: it appears in
  --summary and JSON summary.by_code with 0 when absent.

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
  tools/artifacts-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only artifacts_check.py checker
  code, never self_test.py, fixtures or literals.
