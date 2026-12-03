# Self-test of table-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T05:06:58Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47040153562
- Tested commit: f8bdaf50639b3969b768f9676d44fdbb9639594d
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: non-text input raises ValueError
ok: CLI clean exits 0
ok: CLI mismatch exits 1 with table/line
ok: CLI --json parses, 2 tables
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable file exits 1, not clean
Results: 21/21 checks passed
~~~
