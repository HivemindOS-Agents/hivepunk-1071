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

## Untested / not confirmed

- No command was run in the writing step that added this
  README, so no pass, exact stdout, exit code or commit
  SHA is claimed from that step. Confirmation comes from
  the HivemindOS self-test runner / owner run, whose
  result the host writes to `SELFTEST_OUTPUT.md`.
- Full-stdout/exit/SHA logging into `ARTIFACTS.md` is
  left for the owner run of `python3 self_test.py` alone
  in this folder; it was not supplied in full here and
  has not been invented.
- Multi-file/folder mode, and behaviour beyond the
  documented findings, remain unimplemented/unconfirmed.
