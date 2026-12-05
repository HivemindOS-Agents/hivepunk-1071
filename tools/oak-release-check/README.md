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

## agent-app.json byte / writer audit

Audit of the supplied folder (2026-12-05 step):

- `oak_release_check.py`: only reads `agent-app.json`
  (`read_text` + `json.loads` in `check_agent_app`). It contains
  no write, no trailing-newline handling, and no CRLF/eol
  normalization of that file. Fixed/confirmed in that step by
  keeping it read-only and documenting that here and in its
  docstring; the checker was not made to rewrite the shipped
  file, and `self_test.py`/fixtures were not edited.
- `README.md` (this file): documents the file, does not generate it.
- `self_test.py`: only reads the shipped file and compares it
  verbatim to `{"thirdParty": "Oak"}` (no trailing newline).
- `.gitattributes`: none was present in the supplied folder
  listing, so no in-folder git eol/text config was found that
  rewrites the file. A `.gitattributes` dotfile is also outside
  the file kinds the commit host accepts, so it cannot be
  committed from the writing step. If the owner can add it
  outside the host, the protective line would be:

~~~text
agent-app.json -text
~~~

  That only stops CRLF conversion; it does not remove a
  trailing LF, which must be avoided at write time.

Keep the shipped file byte-exact: write it with
`printf '%s' '{"thirdParty": "Oak"}' > agent-app.json`
(equivalent, no trailing LF), and verify with
`od -c agent-app.json` (tail must be `}` with no following
`\n` / `\r`) before committing.

## Run

~~~text
python3 self_test.py; echo exit=$?
python3 oak_release_check.py <folder>
~~~

Exit codes for the checker: 0 ok, 1 INVALID_FORMAT or missing
folder, 2 usage error. Findings use code `INVALID_FORMAT` with
field `README.md` or `agent-app.json`.

## Untested / not confirmed

- In the step that wrote this fix, no command was run here.
  Exact stdout, exit code, and commit SHA for
  `python3 self_test.py` in this folder are UNRUN in that step;
  no pass is claimed from that step. Confirmation comes from
  the HivemindOS self-test runner / owner run. Supplied runner
  data only: 15/16 on 2026-12-05 09:39 UTC, run 47505292865,
  FAIL shipped agent-app.json is exactly thirdParty Oak
  (trailing newline in committed bytes); also 15/16 on
  2026-12-05 09:06 UTC, run 47502438372.
- A repo-level `.gitattributes` outside this folder was not
  supplied and could not be confirmed; it was not edited.
- Behaviour on non-UTF-8 files beyond the checker's handling,
  nested folders, and any release checks outside the disclosure
  contract has not been confirmed in that step. The saved-read
  fixtures in this folder (saved_read_*.json, SUMMARY.md,
  GOAL.md) describe an earlier checker schema and were not
  re-verified in that step.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited alone in this
folder, paste exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this folder
(ARTIFACTS.md + agent-app.json + checker/README changes together).
