# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T13:16:07Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49114197957
- Tested commit: 26cfd8b168ea4424355c82096d95801ea46c3a0f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: no package.json -> none: got 'none' want 'none'
FAIL: no scripts -> none: got 'none' want 'none'
FAIL: non-hook scripts -> none: got 'none' want 'none'
FAIL: hook script -> present: got 'clean' want 'present'
FAIL: scripts not object -> UNKNOWN: got 'UNKNOWN' want 'UNKNOWN'
FAIL: package.json as dir -> UNKNOWN: got 'UNKNOWN' want 'UNKNOWN'
FAIL: report keys: got ['checks', 'checks_by_name', 'detail', 'details', 'directory', 'errors', 'failures', 'findings', 'folder', 'folder_path', 'has_package_json', 'hooks', 'message', 'name', 'npm_ho
FAIL: cli reports none: got False want True
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli exit 2 on no args: got 1 want 2
FAIL: cli sample mentions clean pin: got False want True
self-test: 13 of 20 checks failed
~~~
