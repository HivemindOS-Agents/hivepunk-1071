# Self-test of tz-names-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-14T19:14:33Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49369996704
- Tested commit: 0e73542e71e4e400f0c83a7eadb96845dc0e8718
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
PASS: api rejects bad chars
PASS: cli exit 2 on bad chars
PASS: api rejects absolute path
PASS: cli exit 2 on absolute path
PASS: api rejects dot-dot
PASS: cli exit 2 on dot-dot
PASS: cli unknown flag exit 2
self-test: all checks passed (45 checks)
~~~
