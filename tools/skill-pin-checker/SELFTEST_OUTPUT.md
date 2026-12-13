# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T15:52:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49130420760
- Tested commit: a0931d256b0567b30640852dc3b9b154b82540b3
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: report keys: got ['checks', 'has_package_json', 'npm_hooks', 'npm_hooks_status', 'ok', 'package_json_problems', 'status', 'summary', 'target'] want ['folder', 'has_package_json', 'npm_hooks', 'o
FAIL: cli reports none: got False want True
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli sample mentions clean pin: got False want True
self-test: 4 of 20 checks failed
~~~
