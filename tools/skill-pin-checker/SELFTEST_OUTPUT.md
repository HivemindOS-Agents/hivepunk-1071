# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T11:58:07Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49106632365
- Tested commit: 2790a905191435e5af90107c89111e6eb865f413
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: bad json -> UNKNOWN: got 'none' want 'UNKNOWN'
FAIL: non-object json -> UNKNOWN: got 'none' want 'UNKNOWN'
FAIL: scripts not object -> UNKNOWN: got 'none' want 'UNKNOWN'
FAIL: package.json as dir -> UNKNOWN: got 'none' want 'UNKNOWN'
FAIL: cli exit 1 for bad json: got 0 want 1
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli json exit 0: got 2 want 0
FAIL: cli json parses: got False want True
FAIL: cli exit 2 on no args: got 1 want 2
FAIL: cli sample exit 1 (has bad json): got 2 want 1
FAIL: cli sample mentions clean pin: got False want True
self-test: 13 of 20 checks failed
~~~
