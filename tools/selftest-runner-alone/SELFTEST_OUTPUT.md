# Self-test of selftest-runner-alone

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T22:43:26Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49174179114
- Tested commit: 36f8438332dbfe433d19dd5a37650f64b7beff39
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: ran in copy, not source folder -- /tmp/selftest-runner-bqwmcfdr/ok-tool
PASS: outside probe reports no leak
PASS: write-back file exists in original folder
PASS: write-back names tool and exit code
PASS: write-back contains stdout section
PASS: write-back contains stderr section
PASS: find_tool_dir resolves plain name under tools/
PASS: find_tool_dir returns None for unknown
self-test: 1 of 20 checks failed: ran in copy, not source folder
~~~
