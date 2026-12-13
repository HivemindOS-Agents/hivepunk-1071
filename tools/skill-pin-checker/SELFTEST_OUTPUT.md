# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T12:37:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49110423970
- Tested commit: 597ffb72507aaf9ff5e2f568848c110565e22715
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: report keys: got ['checks', 'checks_by_name', 'failures', 'has_package_json', 'npm_hooks', 'npm_hooks_status', 'ok', 'package_json_problems', 'parse_errors', 'passed', 'results', 'scripts', 'spe
FAIL: cli reports none: got False want True
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli sample exit 1 (has bad json): got 2 want 1
FAIL: cli sample mentions clean pin: got False want True
self-test: 5 of 20 checks failed
~~~
