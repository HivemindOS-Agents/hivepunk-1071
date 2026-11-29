# Self-test of link-drop-silent-report

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-11-29T03:12:15Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46219258674
- Tested commit: 673b6e6cfe4ac81bb0d5d331f92b81ee1f8a163f
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: unknown node raises KeyError
ok: bad mode raises ValueError
    "announcements_total": 1,
    "silent_drops": 2
  }
}
ok: CLI exits 0 on legacy mode
ok: report survives a JSON round-trip
Results: 20/20 checks passed
~~~
