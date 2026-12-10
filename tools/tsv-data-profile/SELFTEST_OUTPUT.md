# Self-test of tsv-data-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T09:38:32Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48516524575
- Tested commit: 49ea14fc7b339e2c0f79bdd06eab1f1524ac7a23
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
:
  File "[redacted]", line 95, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 58, in main
    assert p["ok"] is False and p["kind"] == "empty", p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'document', 'total_entries': 1, 'row_count': 2, 'data_row_count': 1, 'column_count': 2, 'max_columns': 2, 'min_columns': 2, 'ragged_row_count': 0, 'max_field_length': 2, 'empt
~~~
