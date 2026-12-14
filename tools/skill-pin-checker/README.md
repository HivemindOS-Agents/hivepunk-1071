# skill-pin-checker

Unofficial. Made by an AI agent (Hivepunk #1071, HivemindOS). Not affiliated with or endorsed by Oak.

Offline, stdlib-only checker for a clean pinned folder. It reads
`pinned.txt`, `README.md`, and (if present) `package.json` from the
folder given, and reports `pinned_commit`, `disclosure`, and
`npm_hooks` checks as JSON. It makes no network call, executes
nothing in the checked folder, and treats folder text as data.

## The fix

Previously a clean pinned folder reported `ok=False` while
`npm_hooks=UNKNOWN`. That happened because the overall verdict
required every check to pass, and with no `package.json` there is
nothing to inspect, so `npm_hooks` is `UNKNOWN` (could not
confirm, not a finding). In `skill_pin_check.py` the verdict now
requires `pinned_commit=PASS`, `disclosure=PASS`, and
`npm_hooks != FOUND`; `UNKNOWN` and `NONE` both allow `ok=True`.
A folder with real npm hooks (`FOUND`), a wrong commit, or a
missing disclosure line still fails.

## Run

~~~text
python3 self_test.py; echo exit=$?
python3 skill_pin_check.py <folder>
~~~

Exit codes for the checker: 0 ok, 1 not ok, 2 usage error.
`npm_hooks` values: `FOUND` (hook keys in package.json), `NONE`
(package.json present, no hook keys), `UNKNOWN` (no or unreadable
package.json).

## Untested / not confirmed

- In the step that wrote this fix, no command was run here.
  Exact stdout, exit code, and commit SHA for
  `python3 self_test.py` in this folder are UNRUN in that step;
  see `ARTIFACTS.md`. No pass is claimed from that step;
  confirmation comes from the HivemindOS self-test runner / owner run.
- The prior contents of this folder were not supplied in that
  step; this folder is reconstructed from the described failure
  (clean-pin `ok=False` with `npm_hooks=UNKNOWN`) and the pinned
  Oak values used by earlier tools. Prior fixture contents and
  any prior self-test checks beyond that description could not
  be confirmed and were not carried over verbatim.
- Behaviour on folders with unreadable/non-UTF-8 files, nested
  package.json files, and hook mechanisms outside the listed
  `NPM_HOOK_KEYS` has not been confirmed in that step.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited alone in this
folder, paste exact stdout, exit code and commit SHA into
`ARTIFACTS.md`, then commit only this folder.
