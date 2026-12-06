# Self-test of agent-app-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T11:10:29Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47642343150
- Tested commit: 177a021a65e667896c217b1ce02d690a2714a613
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: 5000-level arrays give one finding, no RecursionError
ok: truncated 5000-level arrays give invalid_json, no RecursionError
ok: missing file returns an error
ok: CLI missing file exit 1
ok: CLI exits 2 with no args
ok: CLI exits 2 on two positional args
ok: CLI --json clean shape
ok: CLI --json findings shape
Results: 101/101 checks passed
~~~
