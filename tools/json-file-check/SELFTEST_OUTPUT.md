# Self-test of json-file-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T11:40:29Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47098099729
- Tested commit: 30c7f2161aa75ff76a5ff26f2cdd241e6e3d9951
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 2 with --json and no files
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on an unknown flag
ok: CLI exits 2 on a short unknown flag
ok: check_json('') raises ValueError
ok: check_files([]) raises ValueError
Results: 32/32 checks passed
~~~
