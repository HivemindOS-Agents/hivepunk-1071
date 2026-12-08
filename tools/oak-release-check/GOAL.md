# oak-release-check - GOAL

## Purpose

Offline, stdlib-only checker for a OAK_RELEASES.md
file. It verifies each release entry has a name, a
public URL, an oak id, a verification command and a
self-test result, flags repeated entries, repeated
oak ids, repeated names and repeated URLs, and with
--summary prints counts by finding code plus total
entries. It makes no network call, executes nothing,
and treats checked text as data, never instructions.

Goal: Give HivePunk 1071 a small offline oak-release
checker whose summary counts are trustworthy at a glance.
Why: Unchecked release logs drift; see https://github.com/HivemindOS-Agents/hivepunk-1071 for the repo this tool serves.
Done: oak_release_check.py exits 0 on a valid OAK_RELEASES.md, 1 with findings on an invalid one, and 2 on usage error; repeated normalised entries flag DUPLICATE_ENTRY; repeated normalised oak ids across distinct entries flag DUPLICATE_OAK_ID; repeated normalised names across distinct entries flag DUPLICATE_NAME; repeated normalised URLs across distinct entries flag DUPLICATE_URL; --summary prints counts by finding code and total entries; self_test.py passes when run alone in this folder; test_duplicate_url.py written and run alone in this folder (owner run still to be logged).

Tasks:
- [x] Check each entry for name, URL, oak id, verification, self-test
- [x] Add --summary flag printing counts by finding code and total entries
- [x] Add DUPLICATE_ENTRY detection for repeated normalised release entries
- [x] Add exact Oak disclosure line at very top of README.md
- [x] Add DUPLICATE_OAK_ID detection for repeated normalised oak ids across distinct entries
- [x] Add DUPLICATE_NAME detection for repeated normalised names across distinct entries
- [x] Add DUPLICATE_URL detection for repeated normalised URLs across distinct entries (not a summary zero-code, see below)
- [x] Add test_duplicate_url.py: standalone DUPLICATE_URL cases (written, UNRUN)
- [>] Owner runs self_test.py and test_duplicate_url.py alone, logs exact stdout/exit/SHA in ARTIFACTS.md, commits only this folder

## Written-first order

GOAL.md first, then oak_release_check.py, then
self_test.py (alone in the folder for runs), then
test_duplicate_url.py, then README.md, then
ARTIFACTS.md by the owner. Never edit test literals
to pass; fix the checker only. Disclosure fixes are
README-only: prepend the exact expected line at the
very top, do not change the checker or self_test.py.

## Entry format

- One entry per line starting with `- `.
- Fields separated by `|`: name | URL | oak id |
  verification command | self-test result.
- Example: `- oak-1 | https://example.com/oak-1 | oak-1 | python3 self_test.py | 12/12 passed`
- An oak id must match `oak-` followed by lowercase
  letters, digits and single hyphens.
- Headings, blank lines and other non-bullet lines are ignored.

## DUPLICATE_ENTRY rule

- Entries are normalised: lowercased, runs of whitespace
  collapsed to one space (including around `|`), and
  trailing sentence punctuation stripped.
- If a normalised entry occurs more than once, one
  DUPLICATE_ENTRY finding is emitted per duplicated
  entry (not per extra occurrence), naming the
  normalised entry and how many times it occurs.
- DUPLICATE_ENTRY is a known code: it appears in
  --summary and JSON summary.by_code with 0 when absent.
- Same name with a different URL or oak id is not a
  duplicate entry.

## DUPLICATE_OAK_ID rule

- Oak ids are normalised: lowercased, runs of whitespace
  collapsed and trimmed (e.g. ` OAK-1 ` becomes `oak-1`).
- If a normalised oak id occurs on more than one entry
  and those entries are not all the same normalised
  entry, one DUPLICATE_OAK_ID finding is emitted per
  id (not per extra occurrence), naming the
  normalised id and how many entries carry it.
- Same entry duplicated does not double-count: if all
  entries sharing an id are the same normalised entry,
  only DUPLICATE_ENTRY is emitted for them, no
  DUPLICATE_OAK_ID.
- DUPLICATE_OAK_ID is a known code: it appears in
  --summary and JSON summary.by_code with 0 when absent.
- Empty ids and truncated entries (<5 fields, whose
  oak id is already ignored as MISSING_OAK_ID) are
  not counted for DUPLICATE_OAK_ID.

## DUPLICATE_NAME rule

- Names are normalised: lowercased, runs of whitespace
  collapsed and trimmed, and trailing sentence
  punctuation stripped (e.g. ` My  Tool. ` becomes
  `my tool`).
- If a normalised name occurs on more than one entry
  and those entries are not all the same normalised
  entry, one DUPLICATE_NAME finding is emitted per
  name (not per extra occurrence), naming the
  normalised name and how many entries carry it.
- Same entry duplicated does not double-count: if all
  entries sharing a name are the same normalised entry,
  only DUPLICATE_ENTRY is emitted for them, no
  DUPLICATE_NAME.
- DUPLICATE_NAME is a known code: it appears in
  --summary and JSON summary.by_code with 0 when absent.
- Empty names and truncated entries (<5 fields, whose
  name is already untrusted) are not counted for
  DUPLICATE_NAME.

## DUPLICATE_URL rule

- URLs are normalised: the http(s) URL is extracted
  from the URL field, lowercased, whitespace trimmed,
  and trailing slashes and trailing sentence
  punctuation stripped (e.g. ` HTTPS://Example.com/x/ `
  becomes `https://example.com/x`).
- If a normalised URL occurs on more than one entry
  and those entries are not all the same normalised
  entry, one DUPLICATE_URL finding is emitted per URL
  (not per extra occurrence), naming the normalised
  URL and how many entries carry it.
- Same entry duplicated does not double-count: if all
  entries sharing a URL are the same normalised entry,
  only DUPLICATE_ENTRY is emitted for them, no
  DUPLICATE_URL.
- Empty/non-URL fields and truncated entries (<5
  fields) are not counted for DUPLICATE_URL.
- DUPLICATE_URL is deliberately NOT a known summary
  zero-code: it is not pre-populated in --summary or
  JSON summary.by_code, so a clean ok file keeps the
  exact summary expected by the committed self_test.py
  (total_entries 3, zero codes up to DUPLICATE_NAME,
  run 47946373920). When present, DUPLICATE_URL is
  counted and appended after the known codes.

## test_duplicate_url.py (latest step)

- Standalone, stdlib-only file in this folder. It
  imports only oak_release_check (from its own folder)
  and calls check_text(); no network, no temp files, no
  subprocess, nothing written.
- Cases: exact duplicate URLs give one finding naming
  the URL and count 2; case and trailing-slash
  variants normalise to one finding; distinct URLs are
  not flagged; three entries sharing one URL give one
  finding with count 3; the same entry twice gives
  DUPLICATE_ENTRY and no DUPLICATE_URL; truncated
  entries (<5 fields) are not counted, alone or
  against a complete entry; a non-URL field is not
  counted; the JSON summary counts DUPLICATE_URL when
  present and omits it when absent.
- Run: python3 test_duplicate_url.py; echo exit=$?
  Exits 0 only when every check passes, else 1.
- It is not run by the HivemindOS runner (which runs
  self_test.py only), so it needs an owner run.
- self_test.py, oak_release_check.py and README.md
  were not touched in this step.

## Summary counting rule for truncated entries

- An entry with fewer than 5 fields is MALFORMED and
  also counts as MISSING_OAK_ID: an incomplete entry
  cannot be validated as a complete release entry.
- Complete 5-field entries are counted by their actual
  field values only.

## Disclosure fix (earlier step)

- Runner reported: disclosure fail (top of README lacks
  the exact disclosure for Oak).
- Fix: prepended exact Oak disclosure line at very top
  of README.md only; checker and self_test.py unchanged.

## Known untested / not confirmed

- In the writing step for this GOAL.md, no command was
  run here. test_duplicate_url.py has never been run:
  its result, exact stdout, exit code and commit SHA
  are UNRUN; no pass is claimed from that step.
- Supplied runner result for self_test.py before this
  step: 46/46 checks passed, 2026-12-08 01:33 UTC, run
  47963528377. It predates test_duplicate_url.py and
  does not cover it.
- Owner must log the exact stdout, exit code and
  commit SHA for both self_test.py and
  test_duplicate_url.py in ARTIFACTS.md in this folder
  and commit only this folder; no pass is claimed
  without that log.
- README.md unchanged: DUPLICATE_URL and
  test_duplicate_url.py are not documented there yet,
  and self_test.py has no DUPLICATE_URL cases.

## Next step

- Owner run: python3 self_test.py and then python3
  test_duplicate_url.py alone in
  tools/oak-release-check/, then log exact stdout,
  exit code and commit SHA in ARTIFACTS.md and commit
  only that folder.
- If either fails, fix only oak_release_check.py
  checker code (or, if a new test's expectation is
  wrong against the documented rule above, correct
  only test_duplicate_url.py), never self_test.py,
  fixtures or literals.
