# Self-test of tabular-csv-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T15:19:22Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48334750207
- Tested commit: 55b3652f8463454e982c49e993fbac933e480933
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
e-self-test/work/tools/tabular-csv-profile/self_test.py", line 29, in main
    assert p["findings"] == ["empty header at column 4", "duplicate header: id",
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "line 3: expected 4 fields, got 2", "line 4: expected 4 fields, got 3"], p
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'total_lines': 4, 'blank_lines': 0, 'row_count': 3, 'column_count': 4, 'header': ['id', 'name', 'id', ''], 'ragged_lines': [3], 'empty_cell_counts': {'id': 1, 'name': 1, '': 0}, 'find
~~~
