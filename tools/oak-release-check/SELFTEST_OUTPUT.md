# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T13:03:36Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47111746490
- Tested commit: 4cca0e293e42456f174f02ba83752512aefa17bd
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 1 on wrong commit
ok: CLI exits 1 on parse error
ok: CLI exits 1 on unreadable file
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on unknown flag
Results: 17/17 checks passed
~~~
