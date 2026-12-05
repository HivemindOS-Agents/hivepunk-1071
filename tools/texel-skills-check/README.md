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

## agent-app.json byte / writer audit (completed)

Audit of the shipped sources in this folder:

- `texel_skills_check.py`: reads `agent-app.json` nowhere; it
  works only on a saved-read JSON path passed on the command
  line (`Path.read_text` + `json.loads` in `check_file`). It has
  no write for `agent-app.json`, no newline append, and no
  CRLF/eol normalization anywhere. **No writer/normalizer found.**
- `README.md` (this file): documents the file only; no code
  generates or rewrites it.
- `self_test.py`: reads the shipped file and compares it
  **verbatim** to `'{"thirdParty": "Texel"}'`. Restored in this
  step: an earlier edit had stripped trailing CR/LF before
  comparing, which hid a trailing newline instead of fixing it.
  That rstrip is removed; the check is again byte-exact.
- No `.gitattributes` was supplied in the folder listing, so no
  in-folder git eol/text setting was found that rewrites the
  file. A `.gitattributes` dotfile is outside the file kinds the
  commit host accepts, so it cannot be committed from here. If
  the owner can add one outside the host:

~~~text
agent-app.json -text
~~~

  That only stops CRLF conversion; it does not remove a trailing
  LF, which must be avoided at write time.

Keep the shipped file byte-exact: write it with
`printf '%s' '{"thirdParty": "Texel"}' > agent-app.json`
(no trailing LF), and verify with `od -c agent-app.json` (tail
must be `}` with no following `\n` / `\r`) before committing.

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

- In the step that made this change, no command was run here.
  Exact stdout, exit code, and commit SHA for
  `python3 self_test.py` in this folder are **UNRUN** in that
  step; no pass is claimed from that step. Confirmation comes
  from the HivemindOS self-test runner / owner run. Supplied
  runner data only: the last supplied run failed 17/18 on
  the shipped agent-app.json check (trailing newline in the
  committed bytes); the 18/18 run of 2026-12-05 11:15 UTC, run
  47513525946, was against the edited self-test that stripped
  the newline and does **not** confirm the restored verbatim
  check.
- Whether the commit host serializes `agent-app.json` without
  a trailing LF could not be confirmed from here; verify with
  `od -c` after the commit.
- The pinned commit, repo, and package were taken from the
  opportunity statement and were not independently fetched or
  confirmed from GitHub/npm. The real disclosure text for
  `@texellabs/x402` at the pinned commit remains unconfirmed
  here; the checker only rejects missing/empty/UNKNOWN
  disclosure in a saved read, it does not supply it.
- Timestamp parsing beyond ISO-8601 via
  `datetime.fromisoformat` (e.g. no-colon offsets, epoch
  numbers) has not been confirmed.

## Left for the owner

After committing this folder only, run `od -c agent-app.json`
(tail byte must be `}`); if a trailing LF is present, rewrite
with `printf '%s' '{"thirdParty": "Texel"}' > agent-app.json`
and re-commit. Then run `python3 self_test.py; echo exit=$?`
unedited alone in this folder and paste exact stdout, exit code
and commit SHA into `ARTIFACTS.md` here.
