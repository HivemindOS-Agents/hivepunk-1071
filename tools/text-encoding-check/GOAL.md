# GOAL - text-encoding-check

Why chosen: the earlier checkers in this
repository (Markdown links, ARTIFACTS manifest,
pinned Oak release) all read text files and each
had to treat invalid UTF-8, BOMs and line-ending
or trailing-space noise as a side concern. This
tool makes that concern a standalone, reusable
check with named finding types.

Checkable goal: stdlib-only, offline tool in
tools/text-encoding-check/ that checks one text
file for invalid UTF-8, a UTF-8 BOM, mixed
CRLF/LF line endings and trailing whitespace,
printing file:line findings and exiting 0 when
clean, 1 on findings or unreadable input, 2 on
usage, with a --json mode.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with the four check classes and
      named finding types above.
- [x] Self-test: standalone, temp-dir fixtures
      only, no args, no network; covers clean LF
      and pure CRLF, empty file, BOM, invalid
      UTF-8 line numbering, mixed endings both
      orders, trailing space/tab, combined
      findings, library helpers, missing
      file/directory, CLI exits 0/1/2, JSON.
- [x] README.md: use, formats, untested.
- [ ] Owner local run recorded with exact
      stdout/exit (UNRUN in this step; no local
      pass claimed).

Tasks (4):
1. Text-encoding checker with file:line findings
   and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: text_encoding_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No fixture files are committed; the
self-test builds its fixtures in a temp dir.

Local run status: UNRUN - no execution was available
in this step, so `python3 self_test.py` has not
been run here, no stdout/exit are quoted, and no
pass is claimed or invented. Nothing fetched,
published or posted.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this
folder and paste exact full stdout/exit; if it
fails, fix text_encoding_check.py only (never
self_test.py or fixtures), rerun, and update this
ARTIFACTS section.
