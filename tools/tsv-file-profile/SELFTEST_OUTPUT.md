# Self-test of tsv-file-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T01:36:32Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48449743031
- Tested commit: fafbd12ac58c52e9caf89fed972d30e22adecafe
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
ools/tsv-file-profile/self_test.py", line 74, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 22, in main
    assert p["ok"] is True and p["total_cells"] == 3 and p["empty_cell_count"] == 1, p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'document', 'columns': ['a', 'b'], 'keys': ['a', 'b'], 'key_count': 2, 'column_count': 2, 'row_count': 1, 'total_entries': 1, 'total_cells': 3, 'blank_rows': 0, 'empty_cell_co
~~~
