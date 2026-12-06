# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T15:27:50Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47667037661
- Tested commit: b81bf0c48855e458856c26bca9a1363b513342e6
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: non-object agent-app.json is INVALID_FORMAT, no crash
ok: missing README is INVALID_FORMAT, no crash
ok: missing folder fails without crash
ok: CLI wrong exit 1
ok: CLI exits 2 with no args
ok: CLI exits 2 on two args
Results: 16/16 checks passed
~~~
