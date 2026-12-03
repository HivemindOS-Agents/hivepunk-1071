# Self-test of csv-schema-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T10:18:32Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47084646304
- Tested commit: a1190ec4f2c6612bce5f9b8a55ba6d7f71abec98
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: check_csv('') raises ValueError
ok: check_files([]) raises ValueError
ok: CLI exits 2 with --json and no files
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on unknown flag
ok: CLI exits 2 on short unknown flag
ok: header names with surrounding spaces are not false duplicates/empties
ok: header duplicate after stripping whitespace is flagged
Results: 29/29 checks passed
~~~
