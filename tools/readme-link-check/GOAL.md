# GOAL - readme-link-check (opp-1071-319)

Why chosen: Markdown READMEs in this repository
accumulate relative links with no mechanical check,
so a moved or renamed file silently breaks them.
This tool checks relative Markdown links against
files on disk, offline, before a note is committed.

Checkable goal: stdlib-only tool in
tools/readme-link-check/ that reads a Markdown file,
checks every relative inline/reference link target
exists relative to that file, prints broken line
numbers, exits 0 when clean, 1 when broken or
unreadable, 2 on usage error.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with documented link handling.
- [x] External/absolute/anchor-only targets
      ignored; fragments, queries and percent-
      escapes handled; line numbers reported.
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers clean,
      broken, images, reference definitions, CLI
      exits 0/1/2 and JSON mode.
- [x] README.md: use and untested areas.
- [ ] Owner local run recorded with exact stdout/exit
      (UNRUN in this step; no local pass claimed).

Tasks (4):
1. Relative Markdown link checker with broken-line
   output and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use + untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: readme_link_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No sample Markdown file is committed;
the self-test builds its fixtures in a temp dir.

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
fails, fix readme_link_check.py only (never
self_test.py or fixtures), rerun, and update this
ARTIFACTS section.
