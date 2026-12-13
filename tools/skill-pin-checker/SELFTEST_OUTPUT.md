# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T15:34:01Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49128444573
- Tested commit: aff6dbf1a24a94becdf26262e15da4077fd11064
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 85, in <module>
    check("cli json shape", parsed[0]["npm_hooks"], "none")
                            ~~^^^^^^^^^^^^^
KeyError: 'npm_hooks'
~~~
