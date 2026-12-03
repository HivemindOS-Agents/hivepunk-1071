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
      no args, no network. Not edited in the fix step.
- [x] Runner failure fixed in the tool (not in tests):
      format_table/format_post now default missing
      kind/description instead of KeyError. See ARTIFACTS.md.
- [x] Supplied runner rerun after the fix: state=passed,
      2026-12-03 01:34 UTC, run 47012624891, tail ending
      'Results: 22/22 checks passed'. See ARTIFACTS.md for
      the verbatim supplied output and its limits.
- [ ] Owner local rerun of `python3 self_test.py; echo exit=$?`
      recorded with exact full stdout/exit and tested commit
      (UNRUN locally in this step; no local pass claimed).
- [ ] No post published until the owner reviews the draft.

Tasks (4):
1. Validating JSON loader for name/url lists - done.
2. Plain-text post + Markdown table writers - done, plus
   missing-field defaults after the runner KeyError.
3. Standalone self-test + README (use and untested) - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files in this folder: dataset_share_pack.py, self_test.py,
README.md, GOAL.md (this file), ARTIFACTS.md. Runner record
supplied at step start for this step: state=passed,
2026-12-03 01:34 UTC, run 47012624891, output tail ending
'Results: 22/22 checks passed' (full verbatim supplied
lines in ARTIFACTS.md). Local rerun status: UNRUN - no
execution was available in this step, so no local full
stdout, no numeric exit=$? line, and no local pass are
claimed or invented here. Tested commit: not supplied in
the step input, so none is invented here. Prior runner
failure (2026-12-03 01:18 UTC, run 47010366996, KeyError:
'kind') and its tool fix are also recorded in ARTIFACTS.md.
Nothing was fetched, posted, or published.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this folder
and paste exact full stdout/exit and the tested commit hash;
then run
`python3 dataset_share_pack.py INPUT.json --out out; echo exit=$?`
on a real caller-supplied list and review the two outputs.
