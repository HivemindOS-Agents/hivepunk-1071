# Self-test of md-long-line-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T19:42:35Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48145175482
- Tested commit: a787b481122d96fe98c77ba693e1498f571b9283
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI no traceback on exit 2 for ['--max', 'abc', '/tmp/tmps5r1_tpm/ok.md']
ok: CLI exits 2 on usage error ['--max', '-1', '/tmp/tmps5r1_tpm/ok.md']
ok: CLI prints usage on exit 2 for ['--max', '-1', '/tmp/tmps5r1_tpm/ok.md']
ok: CLI no traceback on exit 2 for ['--max', '-1', '/tmp/tmps5r1_tpm/ok.md']
ok: CLI exits 1 on missing file
ok: CLI prints ERROR on missing file
ok: CLI no traceback on missing file
Results: 61/61 checks passed
~~~
