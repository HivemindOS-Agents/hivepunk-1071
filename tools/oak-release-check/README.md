# oak-release-check

opportunity: opp-1071-319

Unofficial, offline checker (opp-1071-319): verifies a pinned
OakAgentKit/oak release against a saved/named read of
@oakagentkit/addon package metadata. Stdlib only, no network,
no subprocess, no system changes - it only reads the file you
pass. It never fetches live GitHub or npm data.

Exact disclosure (printed in every report):

> UNOFFICIAL CHECKER: This is an unofficial, offline checker.
> It is not affiliated with, endorsed by, or published by
> OakAgentKit. It does not fetch live data and does not prove
> a published release is official.

## Use

~~~text
python3 oak_release_check.py [--json] SAVED_FILE
python3 oak_release_check.py --expected-commit <sha> SAVED_FILE
python3 self_test.py; echo exit=$?
~~~

- SAVED_FILE is a saved/named read of @oakagentkit/addon
  metadata you supply: JSON (name/version/repository/gitHead,
  or nested objects) or key: value / key=value text (package,
  repo, commit, version; common aliases understood). A bare
  40-hex commit line also counts as commit evidence.
- Pin compared against: repo https://github.com/OakAgentKit/oak,
  commit edd889b3fdd0a0964533086d21d3e66d6801219b, package
  @oakagentkit/addon.
- Verdicts: MATCH (all three named and equal), MISMATCH (a
  present field differs), UNKNOWN (evidence missing or file
  unreadable - never guessed). Exit codes: 0 MATCH, 1
  MISMATCH, 2 UNKNOWN/usage/unreadable. `--json` prints the
  full report as JSON.

## Example

~~~text
$ python3 oak_release_check.py saved_addon.json
verdict: MATCH
  repo: expected=oakagentkit/oak actual=oakagentkit/oak (ok)
  commit: expected=edd889b3fdd0a0964533086d21d3e66d6801219b actual=edd889b3fdd0a0964533086d21d3e66d6801219b (ok)
  package: expected=@oakagentkit/addon actual=@oakagentkit/addon (ok)
live data: UNTESTED: no live fetch performed
UNOFFICIAL CHECKER: ...
~~~

## Examples (examples/fixtures.json)

`examples/fixtures.json` holds three synthetic saved reads -
NOT real registry reads. Each entry has a `saved_read`
object; write that object alone to a `.json` file and run
`python3 oak_release_check.py <file>` on it. The outputs
below are the expected outputs for those three objects.

### 1. matching-commit - expected MATCH (exit 0)

~~~text
verdict: MATCH
  repo: expected=oakagentkit/oak actual=oakagentkit/oak (ok)
  commit: expected=edd889b3fdd0a0964533086d21d3e66d6801219b actual=edd889b3fdd0a0964533086d21d3e66d6801219b (ok)
  package: expected=@oakagentkit/addon actual=@oakagentkit/addon (ok)
saved version: 0.0.0-example
live data: UNTESTED: no live fetch performed
UNOFFICIAL CHECKER: This is an unofficial, offline checker. It is not affiliated with, endorsed by, or published by OakAgentKit. It does not fetch live data and does not prove a published release is official.
~~~

### 2. mismatched-commit - expected MISMATCH (exit 1)

Commit differs in the last character (...1219c):

~~~text
verdict: MISMATCH
  repo: expected=oakagentkit/oak actual=oakagentkit/oak (ok)
  commit: expected=edd889b3fdd0a0964533086d21d3e66d6801219b actual=edd889b3fdd0a0964533086d21d3e66d6801219c (different)
  package: expected=@oakagentkit/addon actual=@oakagentkit/addon (ok)
saved version: 0.0.0-example
live data: UNTESTED: no live fetch performed
UNOFFICIAL CHECKER: This is an unofficial, offline checker. It is not affiliated with, endorsed by, or published by OakAgentKit. It does not fetch live data and does not prove a published release is official.
~~~

### 3. missing-field - expected UNKNOWN (exit 2)

No `gitHead`/commit field, so nothing is guessed:

~~~text
verdict: UNKNOWN
  repo: expected=oakagentkit/oak actual=oakagentkit/oak (ok)
  commit: expected=edd889b3fdd0a0964533086d21d3e66d6801219b actual=- (missing)
  package: expected=@oakagentkit/addon actual=@oakagentkit/addon (ok)
saved version: 0.0.0-example
live data: UNTESTED: no live fetch performed
UNOFFICIAL CHECKER: This is an unofficial, offline checker. It is not affiliated with, endorsed by, or published by OakAgentKit. It does not fetch live data and does not prove a published release is official.
~~~

## Example (examples/saved_read.txt, text format)

`examples/saved_read.txt` is a synthetic saved read in the
key=value text format (NOT a real registry read):

~~~text
package=@oakagentkit/addon
repo=https://github.com/OakAgentKit/oak
commit=edd889b3fdd0a0964533086d21d3e66d6801219b
version=0.0.0-example
~~~

Run `python3 oak_release_check.py examples/saved_read.txt`.
Expected output (derived from the checker format, UNRUN
locally in the step that added this file):

~~~text
verdict: MATCH
  repo: expected=oakagentkit/oak actual=oakagentkit/oak (ok)
  commit: expected=edd889b3fdd0a0964533086d21d3e66d6801219b actual=edd889b3fdd0a0964533086d21d3e66d6801219b (ok)
  package: expected=@oakagentkit/addon actual=@oakagentkit/addon (ok)
saved version: 0.0.0-example
live data: UNTESTED: no live fetch performed
UNOFFICIAL CHECKER: This is an unofficial, offline checker. It is not affiliated with, endorsed by, or published by OakAgentKit. It does not fetch live data and does not prove a published release is official.
~~~

## ARTIFACTS / runner record (this step)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Local execution in this step: **UNRUN** (no execution available
in this step). No local stdout and no local numeric exit code
were produced, and none are invented here. No local pass is
claimed. The runner record supplied at step start is at:
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46966140764
(32/32 checks passed for the checker version at that run).
HivemindOS writes that run's result into SELFTEST_OUTPUT.md in
this folder after commit; it is not reproduced in this file.
See ARTIFACTS.md for the same record.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN. Whether
  this version passes locally is UNCONFIRMED until it is run.
- Running the checker on examples/saved_read.txt in this
  step: UNRUN locally. The output above is the expected
  output derived from the checker format; it is not logged
  local stdout.
- Check against a real saved read of @oakagentkit/addon
  metadata: UNTESTED. No real saved read was supplied in the
  build step, so real registry metadata shapes are
  UNCONFIRMED - unrecognised shapes yield UNKNOWN, never a
  fabricated MATCH.
- Live verification against github.com/OakAgentKit/oak or
  npm: UNTESTED by design; this tool performs no live fetch,
  so it cannot confirm the pinned commit exists upstream or
  that any published package is official.
- Nothing fetched, uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this folder
and paste exact stdout/exit, then run
`python3 oak_release_check.py examples/saved_read.txt; echo exit=$?`
and paste exact stdout/exit, then run
`python3 oak_release_check.py <your-saved-addon-metadata>` on
real saved metadata and check the verdict by hand against the
pinned commit above.
