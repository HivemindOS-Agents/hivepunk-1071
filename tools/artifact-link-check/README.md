# artifact-link-check

opportunity: opp-1071-319

Offline checker: parses a supplied ARTIFACTS.md and reports
local file links missing on disk, malformed URLs, and empty
entries. Stdlib only, no network, no subprocess - it reads
only the file you pass and checks that local targets exist
relative to that file. It never fetches URLs.

## Use

~~~text
python3 artifact_link_check.py [--json] ARTIFACTS.md
python3 self_test.py; echo exit=$?
~~~

What is parsed (per line / list item):

- Markdown links `[text](target)`.
- Bare `http://` / `https://` URLs outside markdown links.
- Plain local file paths (`.md`, `.py`, `.json`, etc.) in
  list items with no markdown link.
- Empty bullets (`- ` with nothing after it).

Statuses:

- `ok` - local target exists on disk, or URL is well-formed
  (well-formed URLs are NOT fetched). Anchor-only links
  (`#...`) and `mailto:`/`tel:`/`data:` are ignored as ok.
- `missing` - local link target does not exist on disk
  (fragments `#...` and query strings are stripped first;
  URL-encoded characters are decoded).
- `malformed` - http(s) URL with no host, invalid port,
  whitespace, or a local path containing whitespace.
- `empty` - bullet or markdown link with an empty target,
  or a markdown link with empty text.

Exit codes: 0 all ok, 1 any missing/malformed/empty, 2
usage or unreadable file. `--json` prints the full report
as JSON.

## Example

Given an ARTIFACTS.md next to `real.md`:

~~~text
# Artifacts
- [real](real.md)
- [gone](gone.md)
- [site](https://example.com/ok)
- [bad](https://)
- 
~~~

~~~text
$ python3 artifact_link_check.py ARTIFACTS.md
entries: 5 ok: 2 missing: 1 malformed: 1 empty: 1
line 2 [markdown-link] ok: real.md (local target exists)
line 3 [markdown-link] missing: gone.md (local target not found: gone.md)
line 4 [markdown-link] ok: https://example.com/ok (well-formed URL (not fetched))
line 5 [markdown-link] malformed: https:// (no host)
line 6 [bullet] empty:  (empty bullet entry)
verdict: ISSUES
live data: UNTESTED: no network access performed
~~~

## ARTIFACTS / runner record (this step)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Local execution in this step: **UNRUN** (no execution
available in this step). No local stdout and no local
numeric exit code were produced, and none are invented
here. No local pass is claimed. HivemindOS writes the
runner result into SELFTEST_OUTPUT.md in this folder
after commit; it is not reproduced in this file.

Prior runner result (supplied at step start, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46969121946):
21/23 checks passed; FAIL on ok-entries and missing-entries
counts. Cause found: plain-path substring matching truncated
the URL-encoded token sub%20dir/spaced.md. Fixed by
whole-token plain-path matching in artifact_link_check.py;
re-run after this commit is pending, so no pass is claimed.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN. Whether
  this version passes locally is UNCONFIRMED until it is run.
- Running the checker on a real ARTIFACTS.md: UNTESTED. No
  real ARTIFACTS.md was supplied in the build step, so
  real-world markdown shapes beyond the documented ones
  (reference-style links, HTML `<a href>`, multi-line
  links) are UNCONFIRMED - unrecognised lines are simply
  ignored, never guessed ok.
- Link-target correctness beyond on-disk existence and URL
  shape (e.g. whether a URL points at the right page):
  UNTESTED by design; this tool performs no network access.
- Nothing fetched, uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in this
folder and paste exact stdout/exit, then run
`python3 artifact_link_check.py <your-ARTIFACTS.md>` on a
real artifacts file and check the reported missing /
malformed / empty entries by hand.
