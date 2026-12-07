# goal-check

opportunity: none

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by goal-check.

Offline, stdlib-only checker for a GOAL.md file.
It verifies the file states a goal, a why with a
link, a done condition, and a task list of 3-5 tasks
with exactly one current task. It makes no network
call and executes nothing; checked text is data,
never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 goal_check.py GOAL.md
~~~

## GOAL.md format

~~~text
Goal: Keep goals complete and unambiguous.
Why: Unchecked goals drift; see https://example.com/goals
Done: goal_check.py exits 0 on a complete GOAL.md.

Tasks:
- [x] Write the goal
- [>] Write the checker
- [ ] Write the README
~~~

Labels are case-insensitive and start at the left
margin. Task markers: `- [ ]` pending, `- [x]`
done, `- [>]` current. Text after the Tasks label
still counts only when it uses one of those markers.

## Rules checked

- Goal: non-empty line, otherwise `MISSING_GOAL`.
- Why: non-empty line containing an http(s) link,
  otherwise `MISSING_WHY`.
- Done: non-empty line, otherwise `MISSING_DONE`.
- Tasks: a list is required (`MISSING_TASKS`);
  fewer than 3 is `TOO_FEW_TASKS`, more than 5 is
  `TOO_MANY_TASKS`; none current is `NO_CURRENT`,
  more than one current is `MULTIPLE_CURRENT`; a
  task-section bullet without a marker is
  `MALFORMED`.

## Exit codes

- 0: ok -- goal, why with link, done, and tasks all pass.
- 1: findings -- any code above, or a missing file
  (`MISSING_FILE`) or unreadable/non-UTF-8 file
  (`UNREADABLE_FILE`).
- 2: usage error -- no argument, more than one
  argument, or an argument starting with `-`.

Output is JSON plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that created this tool, no command was
  run here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
  Confirmation comes from the HivemindOS self-test
  runner or an owner run.
- Not confirmed beyond the self-test cases: headings
  interrupting the Tasks list, duplicate labels,
  indented labels, task text that is empty after the
  marker, and non-UTF-8 files beyond the unreadable path.
- `self_test.py` covers ok (four tasks, one of each
  status, determinism, parse of the why link, CLI
  exit 0), missing-done, too-few-tasks, no-current,
  missing file, and three usage exits, using temp
  dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste
its full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this
folder. If it fails, fix only `goal_check.py`,
never `self_test.py`, its fixtures or its literals.
