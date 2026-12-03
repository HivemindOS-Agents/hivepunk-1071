# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T14:24:32Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47126238282
- Tested commit: d865c8c08762dfa4123142ee2380b96c7f1e4cae
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI --json exits 1 on wrong commit
ok: CLI exits 1 on parse error
ok: CLI exits 1 on unreadable file
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on unknown flag
Results: 27/27 checks passed
~~~
