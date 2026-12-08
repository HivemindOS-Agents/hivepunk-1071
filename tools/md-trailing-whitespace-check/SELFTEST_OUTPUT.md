# Self-test of md-trailing-whitespace-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T14:15:55Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48079297728
- Tested commit: 41ce8cb520051b7c56cce45f010d2b427d3b6829
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI no traceback on exit 2 for ['--help']
ok: CLI exits 2 on usage error ['/tmp/tmpzdx942ub/ok.md', '--x']
ok: CLI prints usage on exit 2 for ['/tmp/tmpzdx942ub/ok.md', '--x']
ok: CLI no traceback on exit 2 for ['/tmp/tmpzdx942ub/ok.md', '--x']
ok: CLI exits 1 on missing file
ok: CLI prints ERROR on missing file
ok: CLI no traceback on missing file
Results: 35/35 checks passed
~~~
