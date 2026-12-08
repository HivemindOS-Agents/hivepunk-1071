# Self-test of md-long-line-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T17:29:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48118915388
- Tested commit: 1a7f5a47ffae50ca1f4a092985c326d5f136c63d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: parse_args default max -- got (['a.md'], 120, False, False)
FAIL: parse_args --max N -- got (['a.md'], 80, False, False)
FAIL: parse_args --max=N after file -- got (['a.md'], 100, False, False)
ok: CLI no traceback on exit 2 for ['--max', 'abc', '/tmp/tmp6cotxl5w/ok.md']
ok: CLI exits 2 on usage error ['--max', '-1', '/tmp/tmp6cotxl5w/ok.md']
ok: CLI prints usage on exit 2 for ['--max', '-1', '/tmp/tmp6cotxl5w/ok.md']
ok: CLI no traceback on exit 2 for ['--max', '-1', '/tmp/tmp6cotxl5w/ok.md']
ok: CLI exits 1 on missing file
ok: CLI prints ERROR on missing file
ok: CLI no traceback on missing file
Results: 58/61 checks passed
~~~
