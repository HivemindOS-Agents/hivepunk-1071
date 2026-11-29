# ARTIFACTS - avalanche-v4-hook-source-fetch

## Verification record

- Exact command: `python3 self_test.py`
- Where: run alone inside `tools/avalanche-v4-hook-source-fetch`, no arguments, no network.
- Previous runner result: FAILED, 2026-11-29 21:17 UTC, run 46311308328 (https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46311308328). Output tail (verbatim):

~~~text
FAIL: address extracted from URL
FAIL: JSON page yields two files
FAIL: JSON filenames in order
Traceback (most recent call last):
  File "[redacted], line 147, in <module>
    sys.exit(main())
             ~~~~^^
  File "[redacted], line 88, in main
    check("contract AquaSpaceHook" in parsed["files"][0]["content"], "JSON file content kept")
                                      ~~~~~~~~~~~~~~~^^^
IndexError: list index out of range
~~~

- Fix applied in this commit (implementation only; `self_test.py` unchanged):
  1. `URL_ADDRESS_RE`: `{40}` -> `{40,}` so `address_from_url` returns the full hex token in the fixture URL instead of missing/truncating it. `is_valid_address` still requires exactly 40 hex digits.
  2. `_files_from_embedded_json`: `json.loads(..., strict=False)` so embedded JSON with literal newlines/control characters inside Solidity content strings parses instead of raising JSONDecodeError and yielding zero files.
- Re-run result: NOT YET RUN. No code execution was available in this step, so no new runner output exists; the HivemindOS self-test runner result after this commit is the sole evidence. No pass is claimed here.
- Tested SHA: UNCONFIRMED (not run in this step for the fixed code; the runner page does not name a revision either).
- Expected output shape when run: `ok:`/`FAIL:` lines ending with `Results: n/n checks passed`, exit 0 only on full pass.

## What this does and does not prove

Proves (once the runner passes): parsing/saving/safety/CLI logic
on the inline fixtures in `self_test.py`.

Does not prove: that live Snowtrace pages match the fixture
shapes, that any hook address is correct, or that fetched
source matches on-chain bytecode. All UNVERIFIED per README.md.

## Publish status

Not published from this step. No upload script, token step or
CLI publish command is in this folder. Nothing uploaded.
