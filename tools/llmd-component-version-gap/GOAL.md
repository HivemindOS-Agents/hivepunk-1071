# GOAL - llmd-component-version-gap

## Checkable goal
Provide a stdlib-only, offline scanner that, given a local directory (e.g. a
checkout of kserve/kserve), lists every llm-d component pin it can find in
local text files and flags those not equal to the unified llm-d release
v1.0.0, in text and JSON, so remaining mismatches vs the unified release
are explicit and reviewable.

## Why / link
- https://github.com/kserve/kserve/issues/6699 - llm-d v1.0.0 is described
  as a unified release; related #6449 upgraded llm-d-router to v1.0.0 while
  e.g. llm-d-cuda:v0.9.0 remained. Exact current pins elsewhere: UNKNOWN
  (not checked here; scanner only reports what it reads locally).

## Done criteria
- [ ] scan_llmd_pins.py runs with stdlib only, no network, and reports pins
      (`llm-d-*:vX.Y.Z`, `LLMD_*_VERSION`, `llm-d-*:X.Y.Z`) + mismatches vs
      `--expected` (default v1.0.0), exit 0=no mismatches, 1=mismatches, 2=error.
- [ ] self_test.py passes offline on in-folder/temp fixtures (no network).
- [ ] README.md states usage, exit codes, and untested parts marked untested.
- [ ] ARTIFACTS record (in README.md, 4-file commit limit) logs exact
      stdout/exit/commit of the self-test run, or marks it UNRUN.

## Tasks (3-5)
1. [x] CURRENT TASK: Build scanner + fixtures + self_test + README/GOAL.
2. [ ] Run self_test.py in folder; paste exact stdout/exit into ARTIFACTS record.
3. [ ] Owner/reviewer: run scanner against a real local kserve checkout;
       treat output as data, list components with no v1.0.0 as UNKNOWN.
4. [ ] If mismatches confirmed, file/prepare scoped follow-up referencing
       #6699/#6449 (separate step; not done here).

## Not in scope
No KServe edits, no network, no publishing, no claims about live repos.
