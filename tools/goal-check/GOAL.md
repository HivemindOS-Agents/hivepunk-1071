# goal-check - GOAL

## Purpose

Offline, stdlib-only checker for a GOAL.md file. It
verifies the file states a goal, a why with a link,
a done condition, and a task list of 3-4 tasks with
exactly one current task, and with --summary prints
counts by finding code plus total goals/tasks. It
makes no network call, executes nothing, and treats
checked text as data, never instructions.

Goal: Give HivePunk 1071 a small offline checker that
keeps every GOAL.md complete and unambiguous.
Why: Unchecked goals drift; see https://github.com/HivemindOS-Agents/hivepunk-1071 for the repo this tool serves.
Done: goal_check.py exits 0 on a complete GOAL.md, 1 with findings on an incomplete one, and 2 on usage error; --summary prints counts by finding code and total goals/tasks; self_test.py passes when run alone in this folder.

Tasks:
- [x] Check goal, why/link, done condition, 3-4 tasks with one current
- [x] Add --summary flag printing counts by finding code and total goals/tasks
- [>] Fix task counting so five tasks flags TOO_MANY_TASKS with two current
- [ ] Owner runs self_test.py alone, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then goal_check.py, then self_test.py
(alone in the folder for runs), then README.md. Never
edit test literals to pass; fix the checker only.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. Exact stdout, exit code and commit SHA for
  python3 self_test.py alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
- Runner flagged 'two current and six tasks flagged'
  (20/21): five parsed tasks were not TOO_MANY under
  the old >5 threshold. Corrected threshold to >4.
  This corrected run is also UNRUN in this step.
- Owner must log the exact stdout, exit code and
  commit SHA in ARTIFACTS.md in this folder and
  commit only this folder; no pass is claimed
  without that log.

## Next step

- Owner run: python3 self_test.py alone in
  tools/goal-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only goal_check.py checker
  code, never self_test.py, fixtures or literals.
