# Self-test of tz-offset-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-14T20:17:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49382936031
- Tested commit: 03ea2dfdef0ecc99b5605d61b0f66285e7dbe345
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
PASS: api parse_at rejects bad time
PASS: cli --at bad time exit2 no-stdout
PASS: cli --at bad time (+json/group) exit2 no-stdout
PASS: api parse_at rejects slash date
PASS: cli --at slash date exit2 no-stdout
PASS: cli --at slash date (+json/group) exit2 no-stdout
PASS: cli unknown flag exit 2
self-test: all checks passed (96 checks)
~~~
