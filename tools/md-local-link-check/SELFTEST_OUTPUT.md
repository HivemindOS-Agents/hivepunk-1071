# Self-test of md-local-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T07:48:41Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48013813159
- Tested commit: a7994c8b73e10ed6d93246660f1c73d942d156a2
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 2 on usage error ('--help',)
ok: CLI prints usage on exit 2
ok: CLI no traceback on exit 2
ok: CLI exits 2 on usage error ('/tmp/tmppdeat9tr/ok.md', '/tmp/tmppdeat9tr/bad.md', '--x')
ok: CLI prints usage on exit 2
ok: CLI no traceback on exit 2
ok: CLI exits 1 when any of several files has a missing target
Results: 36/36 checks passed
~~~
