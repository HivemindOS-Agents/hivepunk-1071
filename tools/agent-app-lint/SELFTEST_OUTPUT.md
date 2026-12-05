# Self-test of agent-app-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-05T23:11:08Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47581001706
- Tested commit: 40da024fa3d43451872e895726dc9b072951ff90
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ok: missing file returns an error
ok: CLI missing file exit 1
ok: CLI exits 2 with no args
ok: CLI exits 2 on two positional args
ok: CLI --json clean shape
FAIL: CLI --json findings shape
Results: 26/27 checks passed
~~~
