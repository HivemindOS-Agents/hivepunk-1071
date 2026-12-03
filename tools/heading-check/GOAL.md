# GOAL - heading-check

Why chosen: Markdown notes in this repository can
silently gain broken heading structure (skipped
levels, duplicate H1 titles, empty headings), which
makes them harder to scan. This tool checks heading
hierarchy mechanically, offline, before a note is
committed.

Checkable goal: stdlib-only tool in
tools/heading-check/ that reads a Markdown file,
checks ATX headings for no level skip >1, a single
H1, and no empty headings, prints issues with line
numbers, exits 0 when clean, 1 when issues or
unreadable, 2 on usage error.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with documented heading rules.
- [x] Fenced-code headings ignored; closing hashes,
      non-headings (#NoSpace, 7 hashes) handled;
      line numbers reported for every issue.
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers clean, skip,
      multiple/missing H1, empty headings, code-fence
      exemption, CLI exits 0/1/2 and JSON mode.
- [x] README.md: use and untested areas.
- [ ] Owner local run recorded with exact stdout/exit
      (UNRUN in this step; no local pass claimed).

Tasks (4):
1. Markdown heading-hierarchy checker with line-
   numbered output and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use + untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: heading_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No sample Markdown file is committed;
the self-test builds its fixtures in a temp dir.

Runner failure supplied for this step: state=failed,
16/17, ranAt 2026-12-03 04:18 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47034167794,
failing check 'empty headings at lines 3 and 5
(+extra H1)'. Root cause, as above: '##   ##' was
read as non-empty. Fix made to heading_check.py
only; self_test.py expectations and fixtures were
not edited.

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
fails, fix heading_check.py only (never self_test.py
or fixtures), rerun, and update this ARTIFACTS
section.
