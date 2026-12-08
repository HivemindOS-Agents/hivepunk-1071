# md-local-link-check - GOAL

## Purpose

Offline, stdlib-only checker for relative local links in
Markdown files given on the command line. It reports
missing targets one per line, makes no network call,
executes nothing, and treats checked text as data,
never instructions.

Goal: Give HivePunk 1071 a small offline Markdown
local-link checker with trustworthy exit codes.
Why: Relative links in notes and docs rot silently; a
tiny checker catches missing targets before committing.
Done: `md_local_link_check.py` exits 0 when every
relative local link in the given .md files resolves,
1 with one `MISSING ...` line per missing target or
one `ANCHOR_MISSING ...` line per missing local anchor,
and 2 on usage error; `self_test.py` passes when run alone
in this folder (owner run, see below); `test_anchor.py`
written and run alone in this folder (owner run still
to be logged); exact stdout, exit code and commit SHA
logged in ARTIFACTS.md by the owner.

Tasks:
- [x] Scan .md files given on CLI for relative local links
- [x] Report missing targets one per line
- [x] Exit 0 ok / 1 missing or unreadable / 2 usage error, no traceback, no network
- [x] README.md: usage, exits 0/1/2, no network/no traceback, untested status
- [x] self_test.py: standalone, fixtures created at run time, run alone in this folder
- [x] Add local anchor checking: ANCHOR_MISSING for fragments with no matching heading slug in an existing .md target
- [x] Add test_anchor.py: standalone anchor cases (written, UNRUN)
- [>] Owner runs `python3 self_test.py` and `python3 test_anchor.py` alone in this folder, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then md_local_link_check.py, then
README.md, then self_test.py / test_anchor.py, then
ARTIFACTS.md by the owner. Never edit test literals
to pass; fix the checker only.

## Link rules

- Inline links and images: `[text](target)` and
  `![alt](target)`, with optional `<...>` around the
  target and an optional title after it.
- Ignored: targets with a scheme (`https:`, `mailto:`,
  `data:`, ...), protocol-relative (`//...`), and
  fragment-only (`#...`) targets.
- For kept targets, any `#fragment` / `?query` is
  stripped and `%XX` escapes are decoded before
  resolving.
- Resolution is relative to the directory containing
  the .md file being scanned. A target counts as
  present if the resolved path exists (file or
  directory).
- Lines inside fenced code blocks (```) are skipped.
- Each missing target is reported on its own line:
  `MISSING <source>:<line>: <target>`.

## Anchor rules (latest step)

- For a kept relative link whose target exists, is a
  `.md` file, and has a non-empty `#fragment`, the
  fragment (URL-decoded) is checked against heading
  slugs in that target file.
- Heading slug: an ATX heading line (outside fenced
  code blocks) with its leading `#`s and surrounding
  whitespace removed, lowercased, punctuation
  stripped, and spaces replaced with hyphens
  (e.g. `## My Heading!` becomes `my-heading`).
- Each fragment with no matching slug is reported on
  its own line: `ANCHOR_MISSING <source>:<line>:
  <target>`, and counts toward exit 1 like `MISSING`.
- Existing `MISSING` behavior is unchanged: a link to
  a missing file still reports only `MISSING`, never
  also `ANCHOR_MISSING`; `scan_text()` still returns
  missing-target entries only. Fragments on non-`.md`
  targets are not anchor-checked.
- Duplicate heading slugs (GitHub-style `-1` suffixes)
  are not generated: a repeated heading yields the
  same slug twice (untested / out of scope).

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. test_anchor.py has never been run: its
  result, exact stdout, exit code and commit SHA are
  UNRUN; no pass is claimed from that step. The
  updated checker's anchor behavior is likewise
  UNRUN from that step.
- Supplied runner result for self_test.py before this
  step: 36/36 checks passed, 2026-12-08 04:48 UTC, run
  47989375398. It predates anchor checking and does
  not cover it; self_test.py itself was not changed.
- ARTIFACTS.md does not exist yet: this step permits
  at most 4 committed files, so the owner must create
  it after running both tests alone in this folder.
- Reference-style links (`[text][ref]`), autolinks,
  and HTML `<a href>` are not scanned (untested /
out of scope).

## Next step

Owner run: `python3 self_test.py` and then
`python3 test_anchor.py` alone in
tools/md-local-link-check/, then log exact stdout,
exit code and commit SHA in ARTIFACTS.md and commit
only that folder. If either fails, fix only
md_local_link_check.py (or, if a new test's expectation
is wrong against the rules above, correct only
test_anchor.py), never fixtures or literals.
