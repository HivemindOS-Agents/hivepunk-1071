# texel-skills-check - GOAL

## Purpose

Offline, stdlib-only checker for a TEXEL_SKILLS.md
file. It verifies each texel-skill entry has a name,
a public URL, a texel id, a verification command and
a self-test result, and with --summary prints counts
by finding code plus total entries. It makes no
network call, executes nothing, and treats checked
text as data, never instructions.

Goal: Give HivePunk 1071 a small offline texel-skills
checker whose summary counts are trustworthy at a glance.
Why: Unchecked skill logs drift; see https://github.com/HivemindOS-Agents/hivepunk-1071 for the repo this tool serves.
Done: texel_skills_check.py exits 0 on a valid TEXEL_SKILLS.md, 1 with findings on an invalid one, and 2 on usage error; --summary prints counts by finding code and total entries; README top carries the exact Texel disclosure line; self_test.py passes when run alone in this folder.

Tasks:
- [x] Check each entry for name, URL, texel id, verification, self-test
- [x] Add --summary flag printing counts by finding code and total entries
- [x] Add standalone self_test.py cases for summary on ok/bad files
- [x] Add exact Texel disclosure line at very top of README.md (README-only fix, checker/self-test unchanged)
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

## Next step

- Owner run: python3 self_test.py alone in
  tools/texel-skills-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only texel_skills_check.py checker
  code, never self_test.py, fixtures or literals.
