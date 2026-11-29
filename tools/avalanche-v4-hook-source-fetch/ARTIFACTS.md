# ARTIFACTS - avalanche-v4-hook-source-fetch

## Verification record

- Exact command: `python3 self_test.py`
- Where: run alone inside `tools/avalanche-v4-hook-source-fetch`, no arguments, no network.
- Output tail: NOT RUN IN THIS STEP. No code execution was available here, so no runner output exists yet; the HivemindOS self-test runner result is the sole evidence.
- Tested SHA: UNCONFIRMED (not run in this step; the runner page does not name a revision either).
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
