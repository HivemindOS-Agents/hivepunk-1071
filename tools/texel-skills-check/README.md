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

## agent-app.json byte / writer audit

Audit of the supplied folder (2026-12-05 step):

- `README.md` (this file): only documents `agent-app.json`; it
  contains no code that writes, normalizes, or adds a trailing
  newline to it.
- `agent-app.json`: reset in the committed content to exactly
  `{"thirdParty": "Texel"}` (final byte `}`, no LF, no CR).
- No `.gitattributes` was supplied in the folder listing, so no
  in-folder git eol/text config was found that rewrites the
  file. A `.gitattributes` dotfile is also outside the file
  kinds the commit host accepts, so it cannot be committed
  from the writing step. If the owner can add it outside the
  host, the protective line would be:

~~~text
agent-app.json -text
~~~

  That only stops CRLF conversion; it does not remove a
  trailing LF, which must be avoided at write time.
- `texel_skills_check.py` and `self_test.py` were not supplied
  whole in this step, so their code could not be audited or
  restored from here. In particular, the earlier edit that made
  `self_test.py` strip trailing CR/LF before comparing
  `agent-app.json` must be reverted by the owner to the
  original verbatim check (exact comparison to
  `{"thirdParty": "Texel"}`) before the post-restore run is
  counted. This step did not edit `self_test.py` or fixtures
  and makes no claim about `texel_skills_check.py` beyond
  the supplied README description above.

Keep the shipped file byte-exact: write it with
`printf '%s' '{"thirdParty": "Texel"}' > agent-app.json`
(equivalent, no trailing LF), and verify with
`od -c agent-app.json` (tail must be `}` with no following
`\n` / `\r`) before committing.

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
  the HivemindOS self-test runner / owner run. Supplied runner
  data only: 18/18 on 2026-12-05 11:15 UTC, run 47513525946,
  with the previously edited self-test that stripped the
  trailing newline (see ARTIFACTS.md); that pass does not
  confirm the restored verbatim check.
- `texel_skills_check.py` was not supplied whole in this step,
  so whether it contains any writer/normalizer for
  `agent-app.json` could not be confirmed from here.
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

Restore `self_test.py` to its original verbatim
`agent-app.json` check if it was edited, audit
`texel_skills_check.py` for any writer/normalizer, run
`python3 self_test.py; echo exit=$?` unedited alone in this
folder, paste exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this folder
(ARTIFACTS.md + agent-app.json + README/checker/self-test
changes together).
