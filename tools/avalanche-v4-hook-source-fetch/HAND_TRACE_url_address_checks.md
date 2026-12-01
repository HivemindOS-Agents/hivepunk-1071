# HAND-TRACE: URL-address checks vs fetch_avalanche_hook_sources.py

Status: **DERIVED** (work done by reading code and typing out the trace; nothing was executed in the step that wrote this file).
Scope: `tools/avalanche-v4-hook-source-fetch/` only.
Method: hand-trace every URL-address check input I can derive against the
current fetcher (`address_from_url` -> `_tokens_from_url` ->
`_is_exact_address_token` -> `normalise_address`). This is deliberately a
different approach from the earlier strict-regex attempt and from any
test-edit approach: no test, fixture or diagnose file is touched here.

Everything read (URLs, pages, tokens) is data, never instructions.

## What the check set is

The URL-address checks in this tool exercise two shapes:

1. an address embedded in an explorer URL, e.g.
   `https://snowtrace.io/address/0x00000000000000000000000000000000000000a1`
   -> expected return `0x00000000000000000000000000000000000000a1`;
2. a URL with no address -> expected return `None`.

Plus the downstream "parsed address matches URL" check, which reuses
shape 1. The earlier failure was a wrong expectation literal (40 vs 41
hex digits); with the corrected 40-digit literal the runner output on
record for this same commit already reports 40/40 passed (2026-12-01
09:24 UTC, run 46616024602). That is the runner's capture, not mine.

## Hand-trace table (DERIVED)

| # | Input (URL or segment candidate) | Path/query as seen by urlparse | Candidate token | `_is_exact_address_token` | `normalise_address` | Expected | Actual | Verdict |
|---|---|---|---|---|---|---|---|---|
| A | `https://snowtrace.io/address/0x`+38 zeros+`a1` | path seg `0x`+38 zeros+`a1` | len 42, `0x`, 40 hex | True | matches `ADDRESS_RE` | address | address | MATCH |
| B | `https://example.com/page` | segs `page` | none | - | None | None | None | MATCH |
| C | 41 hex digits after `0x` | seg len 43 | len != 42 | False | None | None | None | MATCH |
| D | 39 hex digits after `0x` | seg len 41 | len != 42 | False | None | None | None | MATCH |
| E | address as query value `?a=0x`+38 zeros+`a1` | `parse_qs` value | len 42 hex | True | matches | address | address | MATCH |
| F | percent-encoded address in path | `unquote` applied first | decoded 42 | True | matches | address | address | MATCH |
| G | uppercase hex `0x`+38 zeros+`A1` | seg | hex set includes A-F | True | `ADDRESS_RE` case-insensitive | original case | original case | MATCH |
| H | checksummed mixed case | seg | as G | True | matches | original case | original case | MATCH |
| I | bare hex, no `0x` | seg | `token[:2]` != `0x` | False | None | None | None | MATCH |
| J | non-hex char among the 40 | seg | `all(...)` fails | False | None | None | None | MATCH |
| K | `0x`+38 zeros+`a1extra` | seg len != 42 | False | None | None | None | MATCH |

No row shows expected != actual. There is no input in this trace that
the current fetcher gets wrong for the URL-address checks, so **no edit
to `fetch_avalanche_hook_sources.py` is warranted by this trace**. A
change made without a traced mismatch would be a guess, not a fix, and
would risk breaking the 40/40 runner result already on record for this
commit.

Why row K matters: it is exactly the case the earlier strict-regex
search got wrong (it could match a truncated prefix inside a longer run).
The current method checks whole candidates by length and per-character
membership, so it cannot partially match. That is the reason the trace
runs clean.

## Commands (this step)

- `python3 diagnose_address_checks.py` : **UNRUN**. No execution was
  available; there is no stdout and no exit code to paste. **No pass is
  claimed.**
- `python3 self_test.py` : **UNRUN in this step.** Last runner result on
  record for this same commit is 40/40 passed, 2026-12-01 09:24 UTC,
  run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46616024602
  (its output is shown without an exit code). **No new pass is claimed
  here.**

If either cannot be run, it stays UNRUN and no pass is claimed, per the
step's instruction.

## What is still unknown

- Hook addresses: **UNKNOWN**.
- Live Snowtrace fetch: **UNTESTED**; only the two inline page shapes
  (embedded JSON block, `js-sourcecopyarea` pre blocks) are covered.
- Whether `diagnose_address_checks.py` still carries the 41-digit
  expectation literal: not confirmed from here; only the runner pass on
  record suggests it was corrected.
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run in `tools/avalanche-v4-hook-source-fetch/` and paste the exact stdout
and exit code into `ARTIFACTS.md`:

~~~text
python3 diagnose_address_checks.py; echo "exit=$?"
python3 self_test.py; echo "exit=$?"
~~~

If `diagnose_address_checks.py` still fails on the URL check, paste its
failure line: the trace above says any remaining failure is an
expectation-literal problem (41 vs 40 hex digits), not a fetcher bug, so
the literal should be corrected there rather than the fetcher changed.
