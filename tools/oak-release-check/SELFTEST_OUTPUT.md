# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T16:36:00Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47152421787
- Tested commit: 2b0f717f7195300c1338da9214992155de5a9204
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 1 on parse error
ok: CLI exits 1 on unreadable file
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on duplicated --check-provenance
ok: CLI exits 2 on unknown flag
Results: 49/49 checks passed
~~~
