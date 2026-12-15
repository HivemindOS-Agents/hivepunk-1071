# Self-test of duration-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T13:53:43Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49556029242
- Tested commit: c510630c2a547287f0a3df5ae625c2c39252e176
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 155, in <module>
    main()
    ~~^^
  File "[redacted]", line 121, in main
    assert p.returncode == 1, (p.returncode, p.stdout, p.stderr)
           ^^^^^^^^^^^^^^^^^
AssertionError: (2, '', 'usage: duration_rows.py [-h] [--text TEXT] [--json] [path]\nduration_rows.py: error: argument --text: expected one argument\n')
~~~
