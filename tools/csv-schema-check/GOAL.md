# GOAL - csv-schema-check

Checkable goal: an offline CSV schema checker in
tools/csv-schema-check/ that checks CSV files for
column counts consistent with the header,
duplicate and empty header names and blank rows,
prints file:line findings, exits 0 when clean,
1 on any finding or unreadable file, 2 on usage
error, with a --json mode.

Done criteria:
- [x] Checker `csv_schema_check.py` (stdlib only,
      no network) with header/row/blank checks,
      file:line findings, --json, and 0/1/2 exits.
- [x] Standalone `self_test.py` with temp-dir
      fixtures only; local run UNRUN, see
      ARTIFACTS.
- [x] README with exact use and example commands,
      marked untested.
- [ ] Owner local run recorded with exact full
      stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder. Not run in
      this step; no local exit code or local
      pass is claimed here.

Tasks:
1. Checker with column-count, duplicate/empty
   header and blank-row findings - done.
2. --json mode and 0/1/2 exits - done.
3. Standalone temp-dir self-test, README and
   this GOAL record - done in this step;
   run UNRUN.
4. Owner local run with exact stdout/exit and
   a real clean/messy CSV run - pending.

ARTIFACTS: UNRUN - no local run, no pass claimed.
Left for the owner: run the self-test and the
example in README.md unedited and paste exact
stdout/exit and the outputs.
