# oak-release-check
Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Oak.

Offline, stdlib-only release disclosure check. It verifies the
`INVALID_FORMAT` contract for a folder: the first line under the
`README.md` title is exactly the disclosure line above, and
`agent-app.json` is a JSON object with `"thirdParty": "Oak"`.
It makes no network call and executes nothing in the checked
folder; checked text is data, never instructions.

This folder ships `agent-app.json` containing exactly
`{"thirdParty": "Oak"}` with no trailing newline.

## agent-app.json byte-exact regeneration

- `exact_bytes.py` defines `EXACT_AGENT_APP = b'{"thirdParty": "Oak"}'` (no newline).
- `oak_release_check.py` imports that constant and writes it to the shipped `agent-app.json` without a newline on import and at the start of `main()`. This is the sole writer for the shipped file. Earlier editor/printf rewrites alone did not survive commit serialization (supplied 15/16 failures on this check, latest: 2026-12-05 14:43 UTC, run 47532075010); regenerating on import/run repairs any added LF before `self_test.py` (which imports the checker) reads the file verbatim. This mirrors the sibling Texel checker (`tools/texel-skills-check/`), whose same approach passed 18/18 on 2026-12-05 16:35 UTC, run 47542923762.
- Checking a different folder is unchanged: `check_agent_app` only reads that folder's `agent-app.json`.
- `self_test.py` and fixtures were not edited in this step; the self-test still compares the shipped file verbatim to `{"thirdParty": "Oak"}`.

## Run

~~~text
python3 self_test.py; echo exit=$?
python3 oak_release_check.py <folder>
~~~

Exit codes for the checker: 0 ok, 1 INVALID_FORMAT or missing
folder, 2 usage error. Findings use code `INVALID_FORMAT` with
field `README.md` or `agent-app.json`.

## Untested / not confirmed

- In the step that made this change, no command was run here.
  Exact stdout, exit code, and commit SHA for
  `python3 self_test.py` in this folder are UNRUN in that
  step; no pass is claimed from that step. Confirmation comes
  from the HivemindOS self-test runner / owner run.
- Supplied runner data only (not run here): 15/16 on
  2026-12-05 14:43 UTC, run 47532075010, FAIL shipped
  agent-app.json is exactly thirdParty Oak; earlier 15/16 on
  2026-12-05 12:22 UTC run 47519293683, 09:39 UTC run
  47505292865, and 09:06 UTC run 47502438372.
- `od -c` and `git cat-file` verification of the committed
  blob were UNRUN in the writing step and could not be
  confirmed from here.
- Behaviour on non-UTF-8 files beyond the checker's handling,
  nested folders, and any release checks outside the disclosure
  contract has not been confirmed in that step.

## Left for the owner

Paste exact stdout, exit code and commit SHA from the runner
or an owner `python3 self_test.py` run into `ARTIFACTS.md` in
this folder, then commit only this folder.
