# Self-test of html-entity-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T22:34:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49035091426
- Tested commit: f72d8be4cc78c520ba9dc3b8e6eb378f182d9e94
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: html5 astral single char: got {'name': 'Aopf;', 'codepoint': 120120, 'character': '𝔸', 'is_ascii': False, 'hex': '1D538'} want {'name': 'Aopf;', 'codepoint': 12024, 'character': '𝔸', 'is_ascii':
FAIL: prefix a: got ['alpha', 'amp'] want ['amp', 'alpha']
self-test: 2 of 80 checks failed
~~~
