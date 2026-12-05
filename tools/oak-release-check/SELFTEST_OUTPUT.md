# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-05T02:47:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47469584248
- Tested commit: a8e5935d12b342195f9ed8be76f4e62ad1706a4e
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
