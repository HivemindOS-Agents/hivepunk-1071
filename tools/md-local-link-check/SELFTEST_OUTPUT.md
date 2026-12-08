# Self-test of md-local-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T04:48:56Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47989375398
- Tested commit: ecdf66f401be5566d2b64103a9447af6568d0050
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 2 on usage error ('--help',)
ok: CLI prints usage on exit 2
ok: CLI no traceback on exit 2
ok: CLI exits 2 on usage error ('/tmp/tmp4_jdr4y_/ok.md', '/tmp/tmp4_jdr4y_/bad.md', '--x')
ok: CLI prints usage on exit 2
ok: CLI no traceback on exit 2
ok: CLI exits 1 when any of several files has a missing target
Results: 36/36 checks passed
~~~
