# Self-test of artifact-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-02T20:58:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46969121946
- Tested commit: e87c128c7a188a77e3bdb6d1224630367879d728
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: ok entries counted (real, site, anchor, bare, plain-ok, frag)
FAIL: missing entries counted (gone, plain.md)
error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmpfcxvzo6h/nope.md'
ok: CLI exits 2 on unreadable file
ok: --json parses with clean report
ok: unreadable file gives no report, no crash
usage: python3 artifact_link_check.py [--json] ARTIFACTS.md
ok: CLI exits 2 without a file
Results: 21/23 checks passed
~~~
