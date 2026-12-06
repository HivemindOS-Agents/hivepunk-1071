# Self-test of agent-app-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T06:31:03Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47618275722
- Tested commit: f373f6e934ac71b40e4de58725cf66f276f3a66d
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
Results: 91/91 checks passed
~~~
