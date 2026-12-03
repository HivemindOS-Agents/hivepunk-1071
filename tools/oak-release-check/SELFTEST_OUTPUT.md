# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T12:30:59Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47106294632
- Tested commit: bb8623f3f40087d73f2f19c82343a8fd4300a795
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: wrong commit and url are flagged
FAIL: CLI --json exits 0 and reports ok
ok: CLI exits 1 on wrong commit
ok: CLI exits 1 on parse error
ok: CLI exits 1 on unreadable file
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on unknown flag
Results: 15/17 checks passed
~~~
