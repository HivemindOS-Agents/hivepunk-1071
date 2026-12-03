# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T00:13:18Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47001401361
- Tested commit: fcd8b14624e46a7bb2484e901deb0bbd308a32e1
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
error: command must be a non-empty argv list of strings (no shell string)
ok: CLI exits 2 on shell-string plan
error: cannot read plan /tmp/tmpfu_uhngs/nope.json: [Errno 2] No such file or directory: '/tmp/tmpfu_uhngs/nope.json'
ok: CLI exits 2 on unreadable plan
ok: CLI --dry-run prints planned JSON, exit 0
ok: dry-run logged as planned
Results: 27/27 checks passed
~~~
