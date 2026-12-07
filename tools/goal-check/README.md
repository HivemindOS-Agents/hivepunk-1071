# goal-check

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by goal-check.

Offline, stdlib-only checker for a GOAL.md file. It
verifies the file states a goal, a why with a link, a
done condition, and a task list of 3-4 tasks with
exactly one current task and no duplicate task titles,
and with `--summary` prints counts by finding code plus
total goals/tasks. It makes no network call and executes
nothing; checked text is data, never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 goal_check.py GOAL.md
python3 goal_check.py --summary GOAL.md
~~~

With `--summary` (before or after the path) the CLI
prints, after the JSON result:

~~~text
total_goals: 1
total_tasks: 4
MALFORMED: 0
MISSING_GOAL: 0
MISSING_WHY: 0
MISSING_DONE: 0
MISSING_TASKS: 0
TOO_FEW_TASKS: 0
TOO_MANY_TASKS: 0
NO_CURRENT: 0
MULTIPLE_CURRENT: 0
DUPLICATE_TASK: 0
pending: 2
done: 1
current: 1
~~~

Counts are printed for ok and bad files alike, so a
failing file still shows how far it got. The same
counts appear in the JSON as `summary.total_goals`,
`summary.total_tasks`, `summary.by_code` (known codes
present, 0 when absent; other codes such as
`MISSING_FILE` follow in sorted order) and
`summary.by_status` (`pending`, `done`, `current`).
`total_goals` is 1 when a `Goal:` line is present,
else 0; `total_tasks` is the number of parsed tasks.

## GOAL.md format

~~~text
Goal: Ship a tiny checker.
Why: Goals drift; see https://example.com/repo
Done: checker exits 0 on a complete GOAL.md.

Tasks:
- [x] Write the checker
- [>] Add summary flag
- [ ] Update README
~~~

Markers: `- [ ]` pending, `- [x]` done, `- [>]` current.

## Rules checked

- Missing/empty `Goal:`: `MISSING_GOAL`.
- Missing `Why:`, or `Why:` without an `http(s)` link:
  `MISSING_WHY`.
- Missing/empty `Done:`: `MISSING_DONE`.
- No tasks: `MISSING_TASKS`. Under 3: `TOO_FEW_TASKS`.
  Over 4: `TOO_MANY_TASKS`.
- No current task: `NO_CURRENT`. More than one:
  `MULTIPLE_CURRENT`.
- Duplicate task titles: `DUPLICATE_TASK`. Titles are
  compared after normalisation (lowercase, whitespace
  collapsed, trailing punctuation stripped), so
  `Update README`, `UPDATE  README.` and
  `update readme` count as duplicates. One finding is
  emitted per duplicated title, naming the normalised
  title and how many times it occurs.
- Unrecognised task line: `MALFORMED`.
- Missing file: `MISSING_FILE`; unreadable/non-UTF-8:
  `UNREADABLE_FILE`.

## Exit codes

- 0: ok -- every rule passes.
- 1: findings -- any code above.
- 2: usage error -- no path, more than one path, an
  unknown `-` flag, or `--summary` alone/duplicated.

Output is JSON plus summary lines when `--summary` is
given, plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that added `DUPLICATE_TASK`, no command
  was run here. Exact stdout, exit code and commit SHA
  for `python3 self_test.py` alone in this folder are
  UNRUN in that step; no pass is claimed from that step.
  Confirmation comes from the HivemindOS self-test
  runner or an owner run.
- Not confirmed beyond the self-test cases: notes
  paragraphs between `Tasks:` and the task list,
  `Goal:`/`Why:`/`Done:` lines with leading spaces,
  duplicate `Goal:` lines (last one wins), empty task
  titles (ignored by duplicate counting), and titles
  differing only in internal punctuation.
- `self_test.py` covers ok (4 tasks, summary totals
  1 goal/4 tasks with zero codes including
  `DUPLICATE_TASK: 0`, status counts 2/1/1, determinism,
  CLI exit 0, `--summary` before and after the path),
  bad file (missing done, too few tasks, no current;
  summary counts of 2 tasks), summary on a missing
  file (totals 0, exit 1), no-current only, why without
  link, multiple current, bad marker, duplicate titles
  (exact, case/space/punctuation, three copies as one
  finding, two duplicated titles as two findings,
  distinct titles not flagged, CLI `--summary` counting),
  missing file, and usage exits, using temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste
its full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this
folder. If it fails, fix only `goal_check.py`, never
`self_test.py`, its fixtures or its literals.
