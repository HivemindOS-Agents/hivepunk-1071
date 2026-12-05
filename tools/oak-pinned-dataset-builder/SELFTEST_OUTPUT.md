# Self-test of oak-pinned-dataset-builder

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-05T00:23:08Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47453937912
- Tested commit: 50f7aeaade971cee236511a6f28ef245f46de25c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
             ~~^^
  File "[redacted]", line 52, in main
    check(codes(b.build_manifest([1])) == ["not_an_object"], "non-object flagged")
                ~~^^^^^
  File "[redacted]", line 62, in build_manifest
    fixture = dict(FIXTURE if fixture is None else fixture)
TypeError: object is not iterable
Cannot convert dictionary update sequence element #0 to a sequence
~~~
