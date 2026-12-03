# Self-test of artifacts-manifest-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T07:34:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47058997200
- Tested commit: 60e5060d974377089ed022474f6a8f224ce031f2
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ok: check_text None raises ValueError
FAIL: CLI missing file exits 1
ok: invalid UTF-8 error
ok: CLI --json findings parse and exit 1
ok: CLI prints file:line findings
ok: CLI exits 2 without path
ok: CLI exits 2 with two paths
ok: CLI exits 2 on unknown flag
Results: 23/24 checks passed
~~~
