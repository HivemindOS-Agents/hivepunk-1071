# GOAL - json-file-check

Checkable goal: an offline JSON file checker
in tools/json-file-check/ that checks JSON
files for parse errors with file:line,
duplicate keys, empty files, trailing
non-whitespace after the top-level value, and
non-object/array top-level types, prints
file:line findings, exits 0 when clean, 1 on
any finding or unreadable file, 2 on usage
error, with a --json mode.

Done criteria:
- [x] Checker `json_file_check.py` (stdlib
      only, no network) with empty, parse,
      duplicate-key, trailing-data and
      top-level-type findings, file:line
      findings, --json, and 0/1/2 exits.
- [x] Standalone `self_test.py` with temp-dir
      fixtures only, covering clean, parse,
      duplicate, empty, trailing, scalar-top-
      level, unreadable and CLI exits.
- [x] README with exact use and example
      commands, marked untested.
- [ ] Owner local run recorded with exact full
      stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder. Not run in
      this step; no local exit code or local
      pass is claimed here.

Tasks:
1. Checker with parse, duplicate, empty,
   trailing and top-level findings - done.
2. --json mode and 0/1/2 exits - done.
3. Temp-dir self-test, README, GOAL - done in
   this step.
4. Owner local run with exact stdout/exit and
   a real clean/messy JSON run - pending.

ARTIFACTS: UNRUN - no local run, no pass claimed.
Left for the owner: run the self-test and the
example in README.md unedited and paste exact
stdout/exit and the outputs.
