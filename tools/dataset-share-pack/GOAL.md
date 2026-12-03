# GOAL - dataset-share-pack

Why chosen: sharing a set of datasets/tools needs a clean,
reviewable draft and table from a plain local list, without
fetching or posting anything. This tool does exactly that
from a caller-supplied JSON file.

Checkable goal: stdlib-only tool in tools/dataset-share-pack/
that reads only a caller-supplied local JSON list of
name/url items, validates it, and writes share_post.txt
(plain-text draft) and table.md (Markdown table) sorted by
name with pipes escaped.

Done criteria:
- [x] Offline only: no network, no subprocess, no fetch,
      no posting. Reads only the file passed on the command line.
- [x] Validation: non-empty name, http/https URL, no
      duplicate URLs; invalid input exits 2 with an error.
- [x] Both outputs written; post states nothing was fetched
      or posted and prompts review before sharing.
- [x] self_test.py: standalone, temp-dir fixtures only,
      no args, no network.
- [ ] Owner local run of `python3 self_test.py; echo exit=$?`
      recorded with exact stdout/exit (UNRUN in this step;
      no pass claimed - see ARTIFACTS below).
- [ ] No post published until the owner reviews the draft.

Tasks (4):
1. Validating JSON loader for name/url lists - done.
2. Plain-text post + Markdown table writers - done.
3. Standalone self-test + README (use and untested) - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS (UNRUN - no pass claimed)

Files in this folder: dataset_share_pack.py, self_test.py,
README.md, GOAL.md (this file), ARTIFACTS.md. Local self-test
status: UNRUN - no execution was available in this step, so
no local stdout, no numeric exit=$? line, and no pass are
claimed or invented here. See ARTIFACTS.md for the same list
and status. Live/link status: UNTESTED by design (no fetch
performed). Nothing was fetched, posted, or published.
Code and test expectations were not changed in this step.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this folder
and paste exact stdout/exit; then run
`python3 dataset_share_pack.py INPUT.json --out out; echo exit=$?`
on a real caller-supplied list and review the two outputs.
