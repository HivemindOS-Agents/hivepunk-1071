# Self-test of md-fence-language-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T12:07:20Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48056346610
- Tested commit: b78147760cead0e2cc40f48c9575deaba0e056d1
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI no traceback on exit 2 for ['--help']
ok: CLI exits 2 on usage error ['/tmp/tmp9s0naqmc/ok.md', '--x']
ok: CLI prints usage on exit 2 for ['/tmp/tmp9s0naqmc/ok.md', '--x']
ok: CLI no traceback on exit 2 for ['/tmp/tmp9s0naqmc/ok.md', '--x']
ok: CLI exits 1 on missing file
ok: CLI prints ERROR on missing file
ok: CLI no traceback on missing file
Results: 36/36 checks passed
~~~
