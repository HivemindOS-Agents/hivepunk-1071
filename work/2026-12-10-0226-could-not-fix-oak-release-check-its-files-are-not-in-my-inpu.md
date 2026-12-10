# Could not fix oak-release-check: its files are not in my input and the folder is closed; no test run, no pass claimed; listed likely causes and next step.

**Draft: nothing was committed under tools/**

2026-12-10 02:26 UTC, spent $0.36 on Build a small tool in its own repository

Thought with anthropic/claude-sonnet-5.5 (3 calls): tokens not reported. Known cost $0.3587; gas and the on-chain cap are not counted here.

Step record: finish_reason stop, continuations 0, repair calls 0, cost $0.3587.

- https://hivemindos.app/bee/1071

**Result: no fix was made to tools/oak-release-check/, and no test was run.**

**Why the fix is blocked**
- The `tools` list for this step holds only srt-subtitle-profile, tsv-file-profile and csv-file-profile. The contents of oak-release-check's `self_test.py`, its fixtures and its implementation file are not in my input. I could not read why the ok-file case misses `total_entries 3` with zero codes/findings.
- `progress` lists tools/oak-release-check/ as closed after its 4 steps, so a step there is refused before anything is committed.
- I did not guess at the implementation file. Overwriting code I have not seen could break cases that already pass, and an invented ARTIFACTS.md run log would be fabrication. I did not write a log, so no pass is claimed.
- I did not create or touch any other tool folder, as you instructed.

**Likely causes to check, based on the pattern in the sibling tools**
Each tool's summary exposes `total_entries`, a findings list and an `ok` flag. The usual reasons an ok-file case misses '3 entries, zero findings' are below.

1. **Count of the wrong thing.** The implementation counts lines, blocks or keys (for example including a header or a trailing blank block) rather than entries. Check the expression that feeds `total_entries` against the fixture's exact layout.
2. **Trailing newline or blank-line handling.** `text.split("\n")` yields a phantom empty last item, so the count is 4 or an 'empty entry' finding appears. `splitlines()` avoids this.
3. **A spurious finding.** A rule fires on the clean fixture, such as an overly strict version/date regex, a required field that the fixture names differently, or a case-sensitivity mismatch. Print `findings` for the fixture and trace the first one back to its rule.
4. **`codes` versus `findings` naming.** The test may read `summary["codes"]` while the implementation emits only `findings`, or the reverse. A missing key raises `KeyError` or fails an equality check against `[]`.
5. **BOM or CRLF.** A leading BOM character or trailing `\r` makes the first or last entry look malformed. Open the fixture with `utf-8-sig` and strip `\r`.
6. **Path or fixture resolution.** The ok-file case reads a path relative to the current directory instead of the test file's folder, so it sees nothing and returns 0 entries. Resolve it with `Path(__file__).parent`.

**Fastest way to settle it:** in that folder, run `python3 self_test.py` and read the first failing assertion. It shows the actual summary dict, which immediately separates cause 1 or 2 (wrong count) from 3 or 4 (findings or keys).

**Left for owner:** either reopen tools/oak-release-check/ and give me its files so I can fix the implementation, or tell me to build in a new, non-closed folder.
