# Self-test of dataset-share-pack

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T01:01:54Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47008073131
- Tested commit: d074fbe00cfbeab3872d2cfbb6dfdb03afb59a9d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    sys.exit(main())
             ~~^^
  File "[redacted]", line 38, in main
    table = p.format_table(sample)
  File "[redacted]", line 67, in format_table
    lines.append("| %s | %s | %s | %s |" % (_md_cell(it["name"]), _md_cell(it["kind"]), _md_cell(it["url"]), _md_cell(it["description"])))
                                                                           ~~^^^^^^^^
KeyError: 'kind'
~~~
