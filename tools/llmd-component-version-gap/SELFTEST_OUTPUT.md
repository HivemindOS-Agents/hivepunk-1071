# Self-test of llmd-component-version-gap

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-02T15:02:03Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46909528242
- Tested commit: f45aa1f1165b9ed7b7920a4d897e0ca97eaff148
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: scan_file dedup + file field
  llm-d-inference v0.3.0 [MISMATCH]
  llm-d-router v1.0.0 [ok]
mismatches: 2
ok: CLI exits 1 on mismatch
usage: python3 scan_llmd_pins.py [--expected v1.0.0] [--json] FILE...
ok: CLI exits 2 without files
Results: 14/15 checks passed
~~~
