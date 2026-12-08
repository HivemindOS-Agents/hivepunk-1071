# Self-test of md-long-line-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T18:02:13Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48125310895
- Tested commit: 9850f72e3d8536073e122adee3a71086e34eebc3
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI no traceback on exit 2 for ['--max', 'abc', '/tmp/tmpfoldd_3s/ok.md']
ok: CLI exits 2 on usage error ['--max', '-1', '/tmp/tmpfoldd_3s/ok.md']
ok: CLI prints usage on exit 2 for ['--max', '-1', '/tmp/tmpfoldd_3s/ok.md']
ok: CLI no traceback on exit 2 for ['--max', '-1', '/tmp/tmpfoldd_3s/ok.md']
ok: CLI exits 1 on missing file
ok: CLI prints ERROR on missing file
ok: CLI no traceback on missing file
Results: 61/61 checks passed
~~~
