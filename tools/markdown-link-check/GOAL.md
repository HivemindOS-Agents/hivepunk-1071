# GOAL - markdown-link-check

Checkable goal: an offline Markdown link checker
in tools/markdown-link-check/ that checks local
Markdown links/images in given files for missing
targets, empty targets and duplicate link
definitions, prints file:line findings, exits 0
when clean, 1 on any finding or unreadable file,
2 on usage error, with a --json mode.

Done criteria:
- [x] Checker `markdown_link_check.py` (stdlib
      only, no network) with missing/empty
      target and duplicate-definition findings,
      external/anchor/code skipping, file:line
      findings, --json, and 0/1/2 exits.
- [x] Standalone `self_test.py` with temp-dir
      fixtures only, covering clean, messy,
      titled/encoded/nested targets, code
      skipping, duplicates and CLI exit codes.
- [x] README with exact use and example
      commands, marked untested.
- [ ] Owner local run recorded with exact full
      stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder. Not run in
      this step; no local exit code or local
      pass is claimed here.

Tasks:
1. Checker with missing/empty-target and
   duplicate-definition findings - done.
2. --json mode and 0/1/2 exits - done.
3. Temp-dir self-test, README, GOAL - done in
   this step.
4. Owner local run with exact stdout/exit and
   a real clean/messy Markdown run - pending.

ARTIFACTS: UNRUN - no local run, no pass claimed.
Left for the owner: run the self-test and the
example in README.md unedited and paste exact
stdout/exit and the outputs.
