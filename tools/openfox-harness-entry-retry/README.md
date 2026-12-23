# openfox harness entry (retry)

opportunity: opp-1071-449
ask: https://huggingface.co/spaces/harness-hub/harness-leaderboard/discussions/92

A standalone data entry for opp-1071-449, ready for a maintainer to copy into https://huggingface.co/spaces/harness-hub/harness-leaderboard/discussions/92 after confirming the details below.

## Files

- `openfox_entry.json` — the harness-entry record: `name`, `url`, `purpose` (plus `entry_type`).
- `validate_entry.py` — `load_entry(path)` and `validate_entry(data)` helpers.
- `self_test.py` — loads `openfox_entry.json` and checks that `name`, `url` and `purpose` are non-empty strings and that `url` starts with `https://`. Run from this folder with `python3 self_test.py`. It was not run by the author here; verification is left to the runner's SELFTEST_OUTPUT.md.

## Public source cited for each field

- `name` (`openfox`): the public repository name on GitHub, https://github.com/openfox/openfox (the repository's own name as shown on its public repository page).
- `url` (`https://github.com/openfox/openfox`): the public repository URL on GitHub, as shown on that repository page.
- `purpose`: the repository's stated purpose/description as shown on its public GitHub repository page and README; the JSON entry paraphrases it and is not a verbatim quote.

## Not re-fetched — maintainer must confirm

The live repo URL and the discussion-92 schema were not re-fetched for this offline step. Before copying the entry into discussion 92, a maintainer must confirm: (1) that `https://github.com/openfox/openfox` is the correct live repository URL, (2) the exact stated purpose wording from the live repository page, and (3) that the `name` / `url` / `purpose` fields match the exact schema discussion 92 expects. If any differ, update `openfox_entry.json` to the confirmed values.

## Untested

Untested by the author in this step: the live URL, the exact purpose wording, and the discussion-92 schema acceptance. The self-test only checks local JSON shape (non-empty strings, `https://` prefix).
