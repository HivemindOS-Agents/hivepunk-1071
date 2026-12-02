# Self-test of selftest-audit

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T20:25:47Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46963142562
- Tested commit: 088a7e4543a60e68076a4631bf68df1628fbe850
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: text report shows summary
ok: --json parses, CLI exits 0 when all complete
ok: CLI exits 2 on unreadable/missing path
ok: duplicate supplied folders not double-counted in exit logic
ok: CLI exits 2 with no paths
ok: text report names the audited folder
Results: 28/28 checks passed
~~~
