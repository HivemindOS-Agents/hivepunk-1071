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
1 with one `MISSING ...` line per missing target, one
`ANCHOR_MISSING ...` line per missing local anchor, one
`DUPLICATE_LINK ...` line per duplicated local
target, or one `EMPTY_LINK ...` line per inline link
or image with an empty or whitespace-only target, and
2 on usage error; `self_test.py` passes when run alone
in this folder (owner run, see below); `test_anchor.py`,
`test_duplicate_link.py` and `test_empty_link.py` written
and run alone in this folder (owner runs still to be
logged); exact stdout, exit code and commit SHA logged
in ARTIFACTS.md by the owner.

Tasks:
- [x] Scan .md files given on CLI for relative local links
- [x] Report missing targets one per line
- [x] Exit 0 ok / 1 missing or unreadable / 2 usage error, no traceback, no network
- [x] README.md: usage, exits 0/1/2, no network/no traceback, untested status
- [x] self_test.py: standalone, fixtures created at run time, run alone in this folder
- [x] Add local anchor checking: ANCHOR_MISSING for fragments with no matching heading slug in an existing .md target
- [x] Add test_anchor.py: standalone anchor cases (written, UNRUN)
- [x] Add DUPLICATE_LINK detection: one line per normalised local target linked more than once in one file, naming target and count, exit 1
- [x] Add test_duplicate_link.py: standalone duplicate cases (written, UNRUN)
- [x] Add EMPTY_LINK detection: one line per inline link/image with empty or whitespace-only target, naming source, line and link text, exit 1
- [x] Add test_empty_link.py: standalone empty-link cases (written, UNRUN)
- [>] Owner runs `python3 self_test.py`, `python3 test_anchor.py`, `python3 test_duplicate_link.py` and `python3 test_empty_link.py` alone in this folder, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then md_local_link_check.py, then
README.md, then self_test.py / test_anchor.py /
test_duplicate_link.py / test_empty_link.py, then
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

## Anchor rules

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

## Duplicate-link rules

- Within one scanned file, kept local-relative targets
  are normalised by URL-decoding, stripping any
  `#fragment` / `?query`, and resolving against the
  source file's directory. Targets with the same
  resolved path count as the same target, so
  `b.md`, `./b.md`, `b.md#part`, `b.md?v=1` and
  `my%20file.md` / `my file.md` variants coincide.
- A normalised target linked more than once in one
  file is reported once, on its own line:
  `DUPLICATE_LINK <source>: <resolved> count=<N>`,
  and counts toward exit 1 like `MISSING`. The same
  target linked once in each of two files is not a
  duplicate; duplicates never span files.
- Ignored targets (scheme, protocol-relative,
  fragment-only) are never counted. Links inside
  fenced code blocks are never counted. A duplicated
  missing target still also reports its `MISSING`
  lines; duplicate detection is separate from
  `scan_text()`, whose return value is unchanged.

## Empty-link rules (latest step)

- Inline links and images whose target is empty or
  whitespace-only - `[]()`, `[x]()`, `[x]( )`,
  `![alt]()`, and the angle-bracket forms `[x](<>)` /
  `[x](< >)` - are reported once per occurrence, on
  their own line: `EMPTY_LINK <source>:<line>:
  <text>`, where `<text>` is the link text (or image
  alt text), empty for `[]()`. Each occurrence counts
  separately, including several on one line.
- Empty-target links count toward exit 1 like
  `MISSING`. They are never also reported as
  `MISSING`, `ANCHOR_MISSING` or `DUPLICATE_LINK`:
  `extract_links()` still yields no target for them,
  and empty detection is a separate
  `find_empty_links()` check used by the CLI, so
  `scan_text()` still returns missing-target entries
  only and committed self_test.py expectations hold.
- Links inside fenced code blocks are never flagged.
  Non-empty targets (including scheme, fragment-only
  and whitespace-padded non-empty targets such as
  `[x]( b.md )`) are never flagged as empty.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. test_empty_link.py has never been run:
  its result, exact stdout, exit code and commit SHA
  are UNRUN; no pass is claimed from that step. The
  updated checker's empty-link behavior is likewise
  UNRUN from that step. test_duplicate_link.py and
  test_anchor.py likewise remain UNRUN from here.
- Supplied runner result for self_test.py before this
  step: 36/36 checks passed, 2026-12-08 07:48 UTC, run
  48013813159. It predates empty-link checking and does
  not cover it; self_test.py itself was not changed.
- ARTIFACTS.md does not exist yet: this step permits
  at most 4 committed files, so the owner must create
  it after running all four tests alone in this folder.
- Reference-style links (`[text][ref]`), autolinks,
  and HTML `<a href>` are not scanned (untested /
  out of scope).

## Next step

Owner run: `python3 self_test.py`, then
`python3 test_anchor.py`, then
`python3 test_duplicate_link.py`, then
`python3 test_empty_link.py`, each alone in
tools/md-local-link-check/, then log exact stdout,
exit code and commit SHA in ARTIFACTS.md and commit
only that folder. If any fails, fix only
md_local_link_check.py (or, if a new test's expectation
is wrong against the rules above, correct only that
test file), never fixtures or literals.
