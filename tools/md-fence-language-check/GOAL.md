# md-fence-language-check - GOAL

## Purpose

Offline, stdlib-only checker for Markdown fenced code
blocks without a language tag and for opening fences
never closed. It scans .md files given on the command
line, reports each untagged opening fence and each
unclosed opening fence one per line, makes no network
call, executes nothing, and treats checked text as
data, never instructions.

Goal: Give HivePunk 1071 a small offline Markdown
fence-language checker with trustworthy exit codes.
Why: Untagged fences render without syntax
highlighting and are hard to spot by eye; a tiny
checker catches them before committing.
Done: `md_fence_check.py` exits 0 when every fenced
block in the given .md files has a language tag and
is closed, 1 with one `FENCE_NO_LANGUAGE ...` line
per untagged opening fence, one `FENCE_UNCLOSED ...`
line per opening fence never closed by a matching
fence, or an unreadable file, and 2 on usage error;
`self_test.py` passes when run alone in this folder
(owner run, see below); `test_unclosed.py` written
and run alone in this folder (owner run still to be
logged); exact stdout, exit code and commit SHA
logged in ARTIFACTS.md by the owner.

Tasks:
- [x] Scan .md files given on CLI for fenced code blocks
- [x] Report opening fences with no language tag one per line
- [x] Exit 0 ok / 1 findings or unreadable / 2 usage error, no traceback, no network
- [x] README.md: usage, rules, exits 0/1/2, no network/no traceback, untested status
- [x] self_test.py: standalone, fixtures created at run time, run alone in this folder
- [x] Add FENCE_UNCLOSED detection: one line per opening fence never closed by a matching fence, naming source and opening line, exit 1
- [x] Add test_unclosed.py: standalone unclosed-fence cases (written, UNRUN)
- [>] Owner runs `python3 self_test.py` and `python3 test_unclosed.py` alone in this folder, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then md_fence_check.py, then
README.md, then self_test.py / test_unclosed.py,
then ARTIFACTS.md by the owner. Never edit test
literals to pass; fix the checker only.

## Fence rules

- A fence line is a line whose left-stripped text
  starts with 3 or more backticks or 3 or more
  tildes. Backticks are built in code as '`' * 3
  style runs, never a literal triple in this file.
- An opening fence with an empty or whitespace-only
  info string (the text after the fence run) has
  no language tag and is reported once, at its
  opening line: `FENCE_NO_LANGUAGE <source>:<line>`.
- An opening fence with any non-whitespace info
  text (e.g. a language name, optionally followed
  by more text) is not reported for language.
- A closing fence (same fence character, run of
  3+) ends the block and is never reported. A
  fence run of the other character inside a block
  does not close it. An unterminated block runs
  to end of file; its opening is still reported
  once if untagged.
- Inline backticks not at the start of the
  left-stripped line are not fences.
- Any file given on the CLI is scanned as text
  regardless of extension; a missing or unreadable
  file prints an `ERROR ...` line and exits 1.

## Unclosed-fence rules (latest step)

- An opening fence with no matching closing fence
  (same fence character, run of 3 or more) before
  end of file is reported once, at its opening
  line: `FENCE_UNCLOSED <source>:<line>`, and
  counts toward exit 1 like `FENCE_NO_LANGUAGE`.
  This applies whether or not the opening fence
  has a language tag.
- A fence run of the other character inside a
  block does not close it, so a block opened with
  backticks and only ever followed by tilde runs
  is unclosed. At most one unclosed opening per
  file is possible (only the last open block).
- Unclosed detection is separate from
  `scan_text()`: `scan_text()` still returns
  `FENCE_NO_LANGUAGE` entries only (an unterminated
  untagged fence still yields exactly one such
  entry), and `scan_paths()` is unchanged. The
  CLI uses `find_unclosed_fences()` /
  `scan_paths_full()` for the extra check, so
  committed self_test.py expectations hold.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command
  was run here. test_unclosed.py has never been
  run: its result, exact stdout, exit code and
  commit SHA are UNRUN; no pass is claimed from
  that step. The updated checker's unclosed-fence
  behavior is likewise UNRUN from that step.
- Supplied runner result for self_test.py before
  this step: 36/36 checks passed, 2026-12-08
  11:03 UTC, run 48045916495. It predates
  unclosed-fence checking and does not cover it;
  self_test.py itself was not changed.
- ARTIFACTS.md does not exist yet: this step
  permits at most 4 committed files, so the owner
  must create it after running both tests alone
  in this folder.
- Indented code blocks (4 spaces), fences with
  leading indentation beyond left-stripping, and
  info strings with attributes are simplified /
  untested beyond the rules above.

## Next step

Owner run: `python3 self_test.py`, then
`python3 test_unclosed.py`, each alone in
tools/md-fence-language-check/, then log exact
stdout, exit code and commit SHA in ARTIFACTS.md
and commit only that folder. If any fails, fix
only md_fence_check.py (or, if test_unclosed.py's
expectation is wrong against the rules above,
correct only test_unclosed.py), never fixtures
or literals.
