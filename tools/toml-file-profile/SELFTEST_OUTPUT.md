# Self-test of toml-file-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T16:57:58Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48355606363
- Tested commit: dda6a7129fc05205a340cf9dcecec0a52d20ad05
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
rk/bee-self-test/bee-self-test/work/tools/toml-file-profile/self_test.py", line 64, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 14, in main
    assert prof["tables"] == ["server", "server.tls", "paths"], prof
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'table_count': 4, 'tables': ['server', 'server.tls', 'paths', 'paths.empty'], 'total_entries': 8, 'entries': ['title', 'count', 'flag', 'server.host', 'server.port', 'server.tls.enabl
~~~
