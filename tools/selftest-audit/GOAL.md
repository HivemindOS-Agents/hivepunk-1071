# GOAL - selftest-audit

Checkable goal: a small self-tested offline auditor in tools/
inventories supplied tools/ folders and reports, for each
tool folder, whether GOAL.md, README.md, self_test.py and an
ARTIFACTS/SELFTEST record are present or missing - without
executing any other tool and without any network use.

Done criteria:
- [x] audit_selftests.py: stdlib only, no network, no
      subprocess, no importing/executing other tools; reads
      directory listings and file existence only.
- [x] Reports per tool: present/missing for GOAL.md,
      README.md, self_test.py; ARTIFACTS/SELFTEST record
      present if ARTIFACTS.md, SELFTEST_OUTPUT.md,
      SELFTEST.md or ARTIFACTS.txt exists; also lists
      *.py files and other self_test.* variants (e.g.
      self_test.sh) without counting them as self_test.py.
- [x] Accepts a tools root (each subdirectory is a tool) or
      individual tool folders; missing/non-directory paths
      are errors, never silently skipped.
- [x] Text and --json output; exit 0 all complete, 1 any
      missing, 2 usage/unreadable.
- [x] self_test.py: offline, no args, no network, temp-dir
      fixtures only.
- [ ] Owner/runner run of `python3 self_test.py` pasted with
      exact stdout/exit in README.md (UNRUN in build step;
      no pass claimed without logged output).
- [ ] Run against the real supplied tools/ tree (UNTESTED:
      no real tools/ tree supplied in build step).

Tasks:
1. Candidate expansion (root vs single folders) - done.
2. Present/missing + artifacts-record detection - done.
3. Text/JSON report + exit codes - done.
4. Temp-dir self-test fixtures - done.
5. Real tools/ tree audit - awaiting owner.
