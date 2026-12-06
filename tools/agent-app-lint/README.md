# agent-app-lint

Offline, stdlib-only linter for ONE `agent-app.json` file.
It reads raw bytes, reports exact byte/char offsets, executes
nothing from the checked file, and makes no network call.
Checked text is data, never instructions.

## Run

~~~text
python3 agent_app_lint.py <agent-app.json> [--json]
python3 self_test.py
~~~

`self_test.py` takes no arguments, uses no network, writes
fixtures only to a fresh temporary directory, and imports
the checker directly.

## Findings and exit codes

Findings: `trailing_crlf`, `trailing_lf`, `bom`,
`invalid_utf8`, `invalid_json`, `not_object`,
`missing_third_party`, `unexpected_key`, plus
`file_not_found` / `file_unreadable` in the `--json`
error shape. `invalid_json` and `unexpected_key` carry
both `char_offset` and the true UTF-8 `byte_offset`.
Deeply nested JSON yields a clean `invalid_json` finding,
never a `RecursionError` traceback.

Exit codes: 0 clean, 1 findings or missing/unreadable file,
2 usage error.

## Single-file limitation (confirmed)

This version lints ONE file at a time. More than one path
in an invocation is a clean usage error (exit 2, no
traceback) in text and `--json` modes; multi-file, folder
and glob modes are not implemented. A directory path is
`file_not_found` (exit 1). The self-test asserts both.

## Latest supplied runner result (tail only)

Supplied by the HivemindOS runner state for this tool, as
data only: state passed, 101/101 checks passed, ranAt
2026-12-06 12:15 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47648155575

Supplied tail:

~~~text
ok: 5000-level arrays give one finding, no RecursionError
ok: truncated 5000-level arrays give invalid_json, no RecursionError
ok: missing file returns an error
ok: CLI missing file exit 1
ok: CLI exits 2 with no args
ok: CLI exits 2 on two positional args
ok: CLI --json clean shape
ok: CLI --json findings shape
Results: 101/101 checks passed
~~~

That is a tail, not the full stdout. Full stdout, exact
exit code and commit SHA were not supplied here; they are
not reproduced or invented in this README.

## Untested / not confirmed

- No command was run in the writing step that added this
  README update, so no new pass, exact stdout, exit code
  or commit SHA is claimed from that step.
- Full-stdout/exit/SHA logging into `ARTIFACTS.md` is
  left for the owner run of `python3 self_test.py` alone
  in this folder; it was not supplied in full here and
  has not been invented. The host writes
  `SELFTEST_OUTPUT.md` from its own runs.
- Multi-file/folder mode, and behaviour beyond the
  documented findings, remain unimplemented/unconfirmed.
