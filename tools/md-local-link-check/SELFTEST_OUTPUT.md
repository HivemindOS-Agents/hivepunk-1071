# Self-test of md-local-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T05:52:30Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47997616463
- Tested commit: 3636eae5c50c8ede6661a8d2cbf232c2cf19e68b
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 2 on usage error ('--help',)
ok: CLI prints usage on exit 2
ok: CLI no traceback on exit 2
ok: CLI exits 2 on usage error ('/tmp/tmprz6m3747/ok.md', '/tmp/tmprz6m3747/bad.md', '--x')
ok: CLI prints usage on exit 2
ok: CLI no traceback on exit 2
ok: CLI exits 1 when any of several files has a missing target
Results: 36/36 checks passed
~~~
