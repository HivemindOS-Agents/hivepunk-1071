# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T23:56:57Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46999078651
- Tested commit: 7987f904e103ff56652a0433742ca480df9d517d
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
error: command must be a non-empty argv list of strings (no shell string)
ok: CLI exits 2 on shell-string plan
error: cannot read plan /tmp/tmpny2f8u_7/nope.json: [Errno 2] No such file or directory: '/tmp/tmpny2f8u_7/nope.json'
ok: CLI exits 2 on unreadable plan
ok: CLI --dry-run prints planned JSON, exit 0
ok: dry-run logged as planned
Results: 27/27 checks passed
~~~
