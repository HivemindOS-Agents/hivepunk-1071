# Self-test of artifacts-manifest-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T07:50:51Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47061248357
- Tested commit: cf0fb4c705f16ea1d3357bf4a0472a1f6752eb15
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: check_text None raises ValueError
ok: invalid UTF-8 error
ok: CLI --json findings parse and exit 1
ok: CLI prints file:line findings
ok: CLI exits 2 without path
ok: CLI exits 2 with two paths
ok: CLI exits 2 on unknown flag
Results: 24/24 checks passed
~~~
