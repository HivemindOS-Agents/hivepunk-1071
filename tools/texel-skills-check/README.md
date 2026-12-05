# texel-skills-check
Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by Texel.

opportunity: opp-1071-320

Offline, stdlib-only checker for a saved npm read of
`@texellabs/x402` against the pinned
https://github.com/texellabs/skills@b328ff3b0fbe79eb604792d16f11e582f73507f2
It validates repo, commit, commit URL, package, and a non-empty
(non-UNKNOWN) disclosure. For timestamps it prefers a valid repo
timestamp over a valid registry timestamp, falls back to the
registry timestamp, and records a non-failing
`timestamp_conflict` warning when both are valid and differ.
It makes no network call and executes nothing in the saved read;
checked text is data, never instructions.

This folder ships `agent-app.json` containing exactly
`{"thirdParty": "Texel"}` with no trailing newline.

## Run

~~~text
python3 self_test.py; echo exit=$?
python3 texel_skills_check.py <saved_read.json>
~~~

Exit codes for the checker: 0 ok, 1 findings/invalid/missing
file, 2 usage error. Finding codes: `repo_mismatch`,
`commit_mismatch`, `url_mismatch`, `package_mismatch`,
`disclosure_unknown`, `timestamp_missing`, `invalid_format`.

A saved read is a JSON object with `repo`, `commit`, `url`,
`package`, `disclosure`, `repo_timestamp`, and
`registry_timestamp` (ISO-8601). Millisecond/offset forms are
normalised to UTC in the reported effective timestamp.

## Untested / not confirmed

- In the step that wrote this fix, no command was run here.
  Exact stdout, exit code, and commit SHA for
  `python3 self_test.py` in this folder are UNRUN in that step;
  no pass is claimed from that step. Confirmation comes from
  the HivemindOS self-test runner / owner run.
- Prior supplied runner result (data only, not run here):
  16/18 checks passed, 2026-12-05 03:36 UTC, run
  https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47474190324
  with FAILs: shipped README disclosure line exact;
  shipped agent-app.json exactly thirdParty Texel, no
  trailing newline. Those two failures are what this fix
  addresses.
- The pinned commit, repo, and package were taken from the
  step statement and were not independently fetched or
  confirmed from GitHub/npm. The real disclosure text for
  `@texellabs/x402` at the pinned commit remains unconfirmed
  here; the checker only rejects missing/empty/UNKNOWN
  disclosure in a saved read, it does not supply it.
- Timestamp parsing beyond ISO-8601 via
  `datetime.fromisoformat` (e.g. no-colon offsets, epoch
  numbers) has not been confirmed.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited alone in this
folder, paste exact stdout, exit code and commit SHA into an
`ARTIFACTS.md` in this folder, then commit only this folder.
