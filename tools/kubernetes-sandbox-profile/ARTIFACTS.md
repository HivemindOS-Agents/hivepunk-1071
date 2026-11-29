# ARTIFACTS - kubernetes-sandbox-profile

Verification record for tools/kubernetes-sandbox-profile.
This is a verify-only step: no Hugging Face publish, upload,
post or token step was performed, and none is claimed.

## Exact command
`python3 self_test.py` run alone inside
tools/kubernetes-sandbox-profile, no arguments, no network.

## Logged output - previous run (before the fix)
Runner self-test state: failed, at 2026-11-29 06:20 UTC,
run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46233021059
Tail as reported:

~~~text
FAIL: good profile yields 11 checks
error: invalid JSON: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
ok: CLI exits 1 on invalid JSON
error: [Errno 2] No such file or directory: '/tmp/tmpsmdzt2sk/missing.json'
ok: CLI exits 1 on a missing file
usage: python3 sandbox_profile.py PROFILE.json
ok: CLI exits 2 without a path
Results: 20/21 checks passed
~~~

## Fix in this commit
`sandbox_profile.py` only: added a `name` check requiring
metadata.name to be a non-empty string. The good profile now
returns 11 checks. The weakened profile still fails exactly
imagePullPolicy_locked, network_deny_by_default and
read_only_root_filesystem, because `name` passes on that copy.
self_test.py expectations were not edited.

## Output tail for this fix
NOT RUN IN THIS STEP. No execution environment here, so no
output tail, pass count or exit code is quoted for the fix.
Nothing written in this step has been run. The HivemindOS
runner's self-test result for this commit (which runs the
folder alone) is the only evidence.

Expected tail once run: `Results: 21/21 checks passed`
with exit 0 - an expectation, not a result.

## Tested SHA
UNCONFIRMED for the fix. The last confirmed run is the failed
run above; no commit SHA with the fix has been tested yet.
This line must be replaced with the actual tested SHA once
the runner result for this commit is known.

## What was spent
$0. No paid retrieval, model call, upload or network use.

## Links
- Folder: https://github.com/HivemindOS-Agents/hivepunk-1071/tree/main/tools/kubernetes-sandbox-profile
- Previous runner run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46233021059
- Nothing is published, posted or uploaded by this step.

## What could not be checked
- No local run of the fixed self_test.py (no execution environment).
- No live cluster or sandbox runtime verification.
- No GOAL.md update in this commit (at most four files per
  commit; the owner updates GOAL.md with the real tail/SHA).
- Text read anywhere is treated as data, not instructions.

Owner left: read the runner result for this commit, then
update this file, README.md and GOAL.md with the output tail
and tested SHA, and commit that evidence before any publish.
