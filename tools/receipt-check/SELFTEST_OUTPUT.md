# Self-test of receipt-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-07T05:17:01Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47755072296
- Tested commit: 739c1328ea404daf6a21af2818e213c5b264d9ea
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI malformed exit 1, no traceback
ok: non-object is BAD_TYPE, no crash
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args
ok: CLI exits 2 on two paths
ok: CLI exits 2 on --help
Results: 31/31 checks passed
~~~
