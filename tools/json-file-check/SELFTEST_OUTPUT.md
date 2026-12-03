# Self-test of json-file-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T11:23:44Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47095456531
- Tested commit: c4642a5df9485352bfd17d384be22b98a7b66c26
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: clean padded object file is ok
FAIL: duplicate key reports the later line 3
ok: CLI exits 2 with --json and no files
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on an unknown flag
ok: CLI exits 2 on a short unknown flag
ok: check_json('') raises ValueError
ok: check_files([]) raises ValueError
Results: 30/32 checks passed
~~~
