# Self-test of text-encoding-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T08:07:13Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47063627614
- Tested commit: df9f215633dd317d8cdfacd7c92ad6c3af52affa
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: check_text(None) raises ValueError
ok: check_text(123) raises ValueError
ok: check_bytes('text') raises ValueError
ok: check_bytes(None) raises ValueError
ok: check_file missing file unreadable shape
ok: CLI prints file:line findings
ok: CLI --json invalid UTF-8 parses and exits 1
ok: CLI exits 2 without path
ok: CLI exits 2 with two paths
ok: CLI exits 2 on unknown flag
Results: 31/31 checks passed
~~~
