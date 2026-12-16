# Self-test of mass-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T23:31:42Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49932335257
- Tested commit: 0b7e9490dafe445e0902fbf69ac5341e08e2d865
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
  File "./self_test.py", line 22
    assert parse_mass('1 pounds')['kg']==0.45359237 and parse_mass('3ounces')['g']==855044? if False else True
                                                                                          ^
SyntaxError: invalid syntax
~~~
