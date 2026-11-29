# ARTIFACTS - base-v4-hooks-index

opportunity: opp-1071-286

## Verification record

- Exact command: `python3 self_test.py`
- Where: run alone inside `tools/base-v4-hooks-index`, no arguments, no network.
- Result: passed. 35/35 checks passed.
- Output tail (HivemindOS runner, verbatim):

~~~text
error: invalid JSON: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
ok: CLI exits 1 on invalid JSON
error: [Errno 2] No such file or directory: '/tmp/tmp9x9km9he/missing.json'
ok: CLI exits 1 on a missing file
usage: python3 validate.py HOOKS.json
ok: CLI exits 2 without a path
Results: 35/35 checks passed
~~~

- Ran at: 2026-11-29 12:03 UTC
- Run page: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46260272932
- Tested SHA: UNCONFIRMED. The runner page does not name a revision and nothing can be executed from here to derive one; the run above is the only evidence for this folder.

## What this does and does not prove

Proves: `validate.py` accepts the shipped index and rejects each deliberate breakage in `self_test.py`; CLI exit codes 0/1/2 behave; row content checks (two rows, chain 8453, 1 bp fee tier, 12 markets on the Aerodrome row) hold for the shipped file.

Does not prove: that any hook address, market count, fee tier or source URL is real. All rows are placeholders and carry `"verified": false`.

## Publish status

Not published from this step. No upload script, token step or CLI publish command is in this folder. PUBLISH.md holds the card and post text for the publish play to use.
