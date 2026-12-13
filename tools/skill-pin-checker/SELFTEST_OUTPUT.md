# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T15:14:20Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49126367946
- Tested commit: 19e94888d54d0f977d091e5aee59ba910adf8e14
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: report keys: got ['checks', 'checks_by_name', 'failures', 'has_package_json', 'name', 'npm_hooks', 'npm_hooks_status', 'ok', 'package_json_problems', 'scripts', 'specs', 'status', 'summary', 'ta
FAIL: cli reports none: got False want True
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli sample mentions clean pin: got False want True
self-test: 4 of 20 checks failed
~~~
