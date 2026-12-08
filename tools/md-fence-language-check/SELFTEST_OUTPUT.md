# Self-test of md-fence-language-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T11:03:43Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48045916495
- Tested commit: 1dd9109b3e2c9800efa583dfd0d841cac718b6f8
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: CLI no traceback on exit 2 for ['--help']
ok: CLI exits 2 on usage error ['/tmp/tmpby9io_wn/ok.md', '--x']
ok: CLI prints usage on exit 2 for ['/tmp/tmpby9io_wn/ok.md', '--x']
ok: CLI no traceback on exit 2 for ['/tmp/tmpby9io_wn/ok.md', '--x']
ok: CLI exits 1 on missing file
ok: CLI prints ERROR on missing file
ok: CLI no traceback on missing file
Results: 36/36 checks passed
~~~
