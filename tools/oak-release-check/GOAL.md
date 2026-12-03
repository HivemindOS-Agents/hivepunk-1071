# GOAL - oak-release-check (opp-1071-319)

Why chosen: an unofficial offline checker of a pinned
OakAgentKit/oak release against a saved read of
@oakagentkit/addon, with exact disclosure, so a saved read
can be checked without fetching the live package or repo.
Pinned: https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b

Checkable goal: stdlib-only tool in tools/oak-release-check/
that reads only a caller-supplied saved-read file, verifies
package/repo/commit against the pinned values, and prints
verdict + disclosure + saved version (exit 0/1/2).

Done criteria:
- [x] Offline only: no network, no subprocess, no fetch.
- [x] Pinned commit edd889b3fdd0a0964533086d21d3e66d6801219b
      checked exactly; disclosure states unofficial and
      not a live fetch.
- [x] examples/saved_read.txt present and checked by self-test.
- [x] Supplied runner record (prior build): state=passed,
      2026-12-02 23:24 UTC, run 46994258173, 38/38. See
      ARTIFACTS.md for verbatim tail and its limits.
- [ ] Owner local run of `python3 self_test.py; echo exit=$?`
      AND `python3 oak_release_check.py examples/saved_read.txt; echo exit=$?`
      with exact stdout/exit recorded (UNRUN in this step;
      no local pass claimed).
- [ ] No dataset published until owner-recorded local
      self-test passes.

Tasks (4):
1. Pinned saved-read checker with disclosure - done.
2. Standalone offline self-test incl. example file - done.
3. ARTIFACTS.md with runner record, tested commit, UNRUN caveat - done.
4. Owner local runs (both commands) with exact output - pending.
