# SUMMARY - oak-release-check

## Plain-language reading

This tool checks a saved read of `@oakagentkit/addon` against pinned OakAgentKit/oak commit `edd889b3fdd0a0964533086d21d3e66d6801219b`.

The disclosure for that package at that commit is **UNKNOWN**.

That is not a finding about the package. It means: no exact disclosure text has been read and confirmed from the pinned commit's public package files in any step so far, so none is claimed here. Do not treat the checker saying "ok" on a saved read as proof about disclosure wording: it only checks repo, commit, commit URL, package name, and that disclosure is a non-empty string (or matches an expected-disclosure file exactly when one is supplied).

Until the owner reads the pinned commit's public package files and records the exact disclosure text plus its source URL in `saved_read_real.json`, the honest status stays UNKNOWN. With `--check-provenance`, the checker explicitly flags that state as `disclosure_unknown` instead of letting it pass silently.

Known vs UNKNOWN: `saved_read_known.json` has a known/sourced disclosure, but only as an EXAMPLE sourced from `saved_read_example.json` in this folder (expected `--check-provenance --json` exit 0); `saved_read_real.json` is the real fixture with disclosure UNKNOWN (expected exit 1 with `disclosure_unknown`). The known example does not resolve the real UNKNOWN.

## Sourced read attempt (latest step)

Re-checked the pinned URL https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b for @oakagentkit/addon package files: no exact disclosure text was found or confirmed from here, so `saved_read_real.json` keeps disclosure UNKNOWN and its `_provenance` records this re-check. No exact text was invented.

## How to run

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 oak_release_check.py saved_read_known.json --check-provenance --json
python3 oak_release_check.py saved_read_real.json --json
python3 oak_release_check.py saved_read_real.json --check-provenance --json
~~~

- `saved_read_known.json --check-provenance --json`: example-sourced provenance, expected exit 0.
- `saved_read_real.json --json`: checks repo/commit/url/package/disclosure fields only. UNKNOWN is a non-empty string, so this alone does not flag it.
- `saved_read_real.json --check-provenance --json`: also validates `_provenance` and is expected to exit 1 with `disclosure_unknown` while the disclosure is UNKNOWN.
- Exit codes: 0 clean, 1 findings, 2 usage error.

## Results status

- Supplied runner result (supplied data only, not run in this step): self-test passed 49/49, 2026-12-03 17:08 UTC, run 47158776657. Earlier supplied results: 49/49 on 2026-12-03 16:52 UTC run 47155649769; 49/49 on 2026-12-03 16:36 UTC run 47152421787; 49/49 on 2026-12-03 16:19 UTC run 47149184197; 41/41 on 2026-12-03 15:14, 15:30 and 15:46 UTC.
- Direct runs in this step: **UNRUN**. No command was run here, no new pass is claimed, and no exact full stdout/exit for the commands above is recorded from this step. ARTIFACTS.md was not supplied whole in this step and was not replaced here; the owner must update it with the 17:08 run and verify it against the repository copy.

## Left for the owner

Read the pinned commit's public package files, complete `saved_read_real.json` with exact disclosure text + source URL or keep UNKNOWN, run the commands unedited, paste exact stdout/exit into ARTIFACTS.md, update ARTIFACTS.md with run 47158776657.
