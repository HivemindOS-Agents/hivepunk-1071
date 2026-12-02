# Self-test of artifact-link-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T21:14:30Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46972091559
- Tested commit: 0524448e08747102927a6053311557b55eb7c260
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmp95fnwfyw/nope.md'
ok: CLI exits 2 on unreadable file
ok: --json parses with clean report
ok: unreadable file gives no report, no crash
usage: python3 artifact_link_check.py [--json] ARTIFACTS.md
ok: CLI exits 2 without a file
Results: 23/23 checks passed
~~~
