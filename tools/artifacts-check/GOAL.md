# artifacts-check - GOAL

## Purpose

Offline, stdlib-only checker for an ARTIFACTS.md file. It
verifies every listed artifact entry carries a name, a
public URL, a verification command and a self-test
result. It makes no network call, executes nothing,
and treats checked text as data, never instructions.

## Current goals

1. Parse entries: a line starting with `- ` begins an
   entry; indented `Label: value` lines belong to it.
   Labels are name, url (or public url), verification
   (or verification command), and self-test (or result).
2. Each entry has a non-empty name. A nameless entry
   is MALFORMED.
3. Each entry has a public URL that is an http(s) URL.
   Absent is MISSING_URL, present but not http(s) is
   BAD_URL.
4. Each entry has a non-empty verification command.
   Absent is MISSING_VERIFICATION.
5. Each entry has a self-test result containing a
   result word (passed, failed, ok or fail). Absent is
   MISSING_SELFTEST; present without a result word is
   MALFORMED.
6. A file with no entries, or an unreadable or
   non-UTF-8 file, is a finding, never a crash.
7. CLI exit codes stay stable: 0 ok, 1 findings or
   unreadable/missing file, 2 usage error. No traceback.

## Written-first order

GOAL.md first, then artifacts_check.py, then
self_test.py (alone in the folder for runs), then
README.md. Never edit test literals to pass; fix the
checker only.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. Exact stdout, exit code and commit SHA for
  python3 self_test.py alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
- Owner must log the exact stdout, exit code and
  commit SHA in ARTIFACTS.md in this folder and
  commit only this folder; no pass is claimed
  without that log.

## Next step

- Owner run: python3 self_test.py alone in
  tools/artifacts-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If it fails, fix only artifacts_check.py checker
  code, never self_test.py, fixtures or literals.
