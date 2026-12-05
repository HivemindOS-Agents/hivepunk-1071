# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-05T09:39:00Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47505292865
- Tested commit: ed6b52149e966bb725860f573cae25cf44035c5f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: shipped agent-app.json is exactly thirdParty Oak
ok: non-object agent-app.json is INVALID_FORMAT, no crash
ok: missing README is INVALID_FORMAT, no crash
ok: missing folder fails without crash
ok: CLI wrong exit 1
ok: CLI exits 2 with no args
ok: CLI exits 2 on two args
Results: 15/16 checks passed
~~~
