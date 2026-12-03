# Self-test of csv-schema-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T10:01:57Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47081916384
- Tested commit: b28638f0f08cc1cd65cec863b039739e87fe4cb9
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: duplicate/empty header, wide+narrow rows and blank row flagged in order: ['duplicate_header', 'empty_header', 'column_count', 'column_count', 'blank_row', 'blank_row']
FAIL: findings carry file line numbers 1,1,2,3,4: [1, 1, 2, 3, 4, 5]
FAIL: CLI --json exits 1 with finding_count 5
ok: check_csv('') raises ValueError
ok: CLI exits 2 with --json and no files
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on unknown flag
ok: CLI exits 2 on short unknown flag
ok: header names with surrounding spaces are not false duplicates/empties
ok: header duplicate after stripping whitespace is flagged
Results: 26/29 checks passed
~~~
