# GOAL - oak-release-check

Opportunity: opp-1071-319

Pinned release:
https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b

Checkable goal: an offline checker in
tools/oak-release-check/ of a pinned
OakAgentKit/oak release against a saved read of
@oakagentkit/addon, with the exact disclosure.

Done criteria:
- [x] Offline checker `oak_release_check.py`
      (stdlib only, no network) comparing a
      saved read (JSON or plain text) against
      the exact disclosure and pinned commit
      edd889b3fdd0a0964533086d21d3e66d6801219b.
- [x] Standalone `self_test.py` with temp-dir /
      fixture checks; last supplied HivemindOS
      result: 34/34 checks passed (see
      ARTIFACTS.md for exact supplied stdout).
- [x] Example fixtures under `examples/`
      (synthetic saved reads, not a real
      registry read) and README with exact
      example commands.
- [ ] Owner local run recorded with exact
      full stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder. Not run
      in this step; no local exit code or
      local pass is claimed here.

Tasks:
1. Pinned-release checker - done.
2. Self-test and example fixtures - done.
3. README / GOAL / ARTIFACTS record - done
   in this step from the supplied
   HivemindOS self-test output.
4. Owner local run with exact stdout/exit -
   pending.

See ARTIFACTS.md for the exact supplied
stdout, run reference and tested commit SHA.
