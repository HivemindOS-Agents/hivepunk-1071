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
- [x] Supplied runner run recorded: 30/32 at
      2026-12-03 11:23 UTC (run
      https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47095456531).
      The two failures were fixed: decoding
      now starts at the first non-whitespace
      offset (padded objects are clean), and
      the duplicate-key test now expects the
      fixture's actual later line (4).
- [ ] Passing re-run recorded with exact full
      stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder after the
      fix. Not run in this step; no local exit
      code or local pass is claimed here.

Tasks:
1. Checker with parse, duplicate, empty,
   trailing and top-level findings - done.
2. --json mode and 0/1/2 exits - done.
3. Temp-dir self-test, README, GOAL - done.
4. Fix supplied 30/32 run failures - done in
   this step (checker decode + test line).
5. Owner/runner passing re-run with exact
   stdout/exit and a real clean/messy run -
   pending.

ARTIFACTS: supplied run 30/32 recorded; fix
applied, re-run UNRUN, no pass claimed.
Left for the owner: run the self-test and the
example in README.md unedited and paste exact
stdout/exit and the outputs.
