# oak-release-check - GOAL

## Purpose

Offline, stdlib-only checker for a OAK_RELEASES.md
file. It verifies each release entry has a name, a
public URL, an oak id, a verification command and a
self-test result, flags repeated entries, and with
--summary prints counts by finding code plus total
entries. It makes no network call, executes nothing,
and treats checked text as data, never instructions.

Goal: Give HivePunk 1071 a small offline oak-release
checker whose summary counts are trustworthy at a glance.
Why: Unchecked release logs drift; see https://github.com/HivemindOS-Agents/hivepunk-1071 for the repo this tool serves.
Done: oak_release_check.py exits 0 on a valid OAK_RELEASES.md, 1 with findings on an invalid one, and 2 on usage error; repeated normalised entries flag DUPLICATE_ENTRY; --summary prints counts by finding code and total entries; self_test.py passes when run alone in this folder.

Tasks:
- [x] Check each entry for name, URL, oak id, verification, self-test
- [x] Add --summary flag printing counts by finding code and total entries
- [x] Add DUPLICATE_ENTRY detection for repeated normalised release entries
- [x] Add exact Oak disclosure line at very top of README.md
- [>] Owner runs self_test.py alone, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then oak_release_check.py, then
self_test.py (alone in the folder for runs), then
README.md, then ARTIFACTS.md by the owner. Never
edit test literals to pass; fix the checker only.
Disclosure fixes are README-only: prepend the exact
expected line at the very top, do not change the
checker or self_test.py.

## Entry format

- One entry per line starting with `- `.
- Fields separated by `|`: name | URL | oak id |
  verification command | self-test result.
- Example: `- oak-1 | https://example.com/oak-1 | oak-1 | python3 self_test.py | 12/12 passed`
- An oak id must match `oak-` followed by lowercase
  letters, digits and single hyphens.
- Headings, blank lines and other non-bullet lines are ignored.

## DUPLICATE_ENTRY rule

- Entries are normalised: lowercased, runs of whitespace
  collapsed to one space (including around `|`), and
  trailing sentence punctuation stripped.
- If a normalised entry occurs more than once, one
  DUPLICATE_ENTRY finding is emitted per duplicated
  entry (not per extra occurrence), naming the
  normalised entry and how many times it occurs.
- DUPLICATE_ENTRY is a known code: it appears in
  --summary and JSON summary.by_code with 0 when absent.
- Same name with a different URL or oak id is not a
  duplicate entry.

## Summary counting rule for truncated entries

- An entry with fewer than 5 fields is MALFORMED and
  also counts as MISSING_OAK_ID: an incomplete entry
  cannot be validated as a complete release entry.
- Complete 5-field entries are counted by their actual
  field values only.

## Disclosure fix (latest step)

- Runner reported: disclosure fail (top of README lacks
  the exact disclosure for Oak).
- Fix: prepended exact Oak disclosure line at very top
  of README.md only; checker and self_test.py unchanged.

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
  tools/oak-release-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only oak_release_check.py checker
  code, never self_test.py, fixtures or literals.
