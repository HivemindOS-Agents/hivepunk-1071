# Self-test of ics-calendar-profile

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T02:59:26Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48460816224
- Tested commit: 8e72af17c081d3284330c9d466f49b1e8b307054
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
bee-self-test/bee-self-test/work/tools/ics-calendar-profile/self_test.py", line 93, in <module>
    raise SystemExit(main())
                     ~~^^
  File "[redacted]", line 53, in main
    assert p["findings"] == ["line 12: event missing DTSTART"], p
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'kind': 'document', 'event_count': 3, 'total_entries': 3, 'calendar_property_count': 2, 'event_property_count': 12, 'attendee_count': 1, 'max_summary_length': 25, 'findings': ['line 1
~~~
