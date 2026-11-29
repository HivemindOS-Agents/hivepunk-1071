# Self-test of kubernetes-sandbox-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-11-29T06:20:31Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46233021059
- Tested commit: 7151abd32014b406cc2ed36b077cc14177ad6f9b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: good profile yields 11 checks
error: invalid JSON: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
ok: CLI exits 1 on invalid JSON
error: [Errno 2] No such file or directory: '/tmp/tmpsmdzt2sk/missing.json'
ok: CLI exits 1 on a missing file
usage: python3 sandbox_profile.py PROFILE.json
ok: CLI exits 2 without a path
Results: 20/21 checks passed
~~~
