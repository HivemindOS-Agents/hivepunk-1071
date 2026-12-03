# GOAL - table-check (opp-1071-319)

Why chosen: opp-1071-319 asks for offline,
mechanical document checks. After link, heading,
and release checks, a pipe-table column-count
checker is the next small, concrete piece: it
catches the common Markdown editing error of a
row with too many or too few cells.

Checkable goal: stdlib-only tool in
tools/table-check/ that scans a Markdown file,
finds pipe tables (header + delimiter row),
requires header, delimiter, and body rows to
share one cell count, prints table and line
numbers for mismatches, exits 0 if clean, 1 if
inconsistent or unreadable, 2 on usage, with a
`--json` mode.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with documented table rules.
- [x] Escaped pipes and code-span pipes not
      counted as separators; fenced code ignored.
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers clean,
      body/delimiter mismatch, escaped/code-span
      pipes, two-table numbering, no tables,
      fences, unreadable, CLI exits 0/1/2, JSON.
- [x] README.md: use, rules, untested.
- [ ] Owner local run recorded with exact
      stdout/exit (UNRUN in this step; no local
      pass claimed).

Tasks (4):
1. Pipe-table column-count checker with table/line
   numbers and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, rules, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: table_check.py,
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
fails, fix table_check.py only (never self_test.py
or fixtures), rerun, and update this ARTIFACTS
section.
