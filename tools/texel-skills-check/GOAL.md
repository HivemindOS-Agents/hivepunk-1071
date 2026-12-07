# texel-skills-check - GOAL

## Purpose

Offline, stdlib-only checker for a TEXEL_SKILLS.md
file. It verifies each texel-skill entry has a name,
a public URL, a texel id, a verification command and
a self-test result, flags repeated entries, and with
--summary prints counts by finding code plus total
entries. It makes no network call, executes nothing,
and treats checked text as data, never instructions.

Goal: Give HivePunk 1071 a small offline texel-skills
checker whose summary counts are trustworthy at a glance.
Why: Unchecked skill logs drift; see https://github.com/HivemindOS-Agents/hivepunk-1071 for the repo this tool serves.
Done: texel_skills_check.py exits 0 on a valid TEXEL_SKILLS.md, 1 with findings on an invalid one, and 2 on usage error; repeated normalised entries flag DUPLICATE_ENTRY; --summary prints counts by finding code and total entries; README top carries the exact Texel disclosure line; self_test.py passes when run alone in this folder.

Tasks:
- [x] Check each entry for name, URL, texel id, verification, self-test
- [x] Add --summary flag printing counts by finding code and total entries
- [x] Add standalone self_test.py cases for summary on ok/bad files
- [x] Add exact Texel disclosure line at very top of README.md (README-only fix, checker/self-test unchanged)
- [x] Fix summary counting on bad file: truncated entries (<5 fields) count as missing texel id, so the bad-file fixture counts total 2, MISSING_SELFTEST 2, MISSING_TEXEL_ID 2 (checker only, self_test.py/fixtures unchanged)
- [x] Add DUPLICATE_ENTRY detection for repeated normalised texel-skill entries (checker only, self_test.py cases added)
- [>] Owner runs self_test.py alone, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then texel_skills_check.py, then
self_test.py (alone in the folder for runs), then
README.md, then ARTIFACTS.md by the owner. Never
edit test literals to pass; fix the checker only.

## Entry format

- One entry per line starting with `- `.
- Fields separated by `|`: name | URL | texel id |
  verification command | self-test result.
- Example: `- pixel-art | https://example.com/texel-pixel-art | texel-pixel-art | python3 self_test.py | 12/12 passed`
- A texel id must match `texel-` followed by lowercase
  letters, digits and single hyphens.
- Headings, blank lines and other non-bullet lines are ignored.

## Summary counting rule for truncated entries

- An entry with fewer than 5 fields is MALFORMED and
  also counts as MISSING_TEXEL_ID, even if a texel-like
  value appears in field 3: an incomplete entry cannot
  be validated as a complete texel-skill entry.
- This makes the self-test bad file (one 4-field entry
  and one 1-field entry) count total_entries 2,
  MISSING_SELFTEST 2 and MISSING_TEXEL_ID 2.
- Complete 5-field entries are counted by their actual
  field values only.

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
- Same name with a different URL or texel id is not a
  duplicate entry.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. Exact stdout, exit code and commit SHA for
  python3 self_test.py alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
- Owner must log the exact stdout, exit code and
  commit SHA in ARTIFACTS.md in this folder and
  commit only this folder; no pass is claimed
  without that log.
- Disclosure fix is a README top-line change only;
  no checker or self-test change was made in that step.
- Truncated-entry counting fix changes only
  texel_skills_check.py; self_test.py was not edited.
- DUPLICATE_ENTRY step: no command was run here, so
  exact stdout/exit/SHA are UNRUN in that step.

## Next step

- Owner run: python3 self_test.py alone in
  tools/texel-skills-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only texel_skills_check.py checker
  code, never self_test.py, fixtures or literals.
