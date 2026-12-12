# Goal

In `tools/http-status-rows/` only: build a small offline, stdlib-only
tool that lists HTTP status codes via `http.client.responses()`
(sorted numerically) and emits deterministic CSV/JSON rows with
columns derivable without network (`code`, `name`, `category`,
`is_error`), with `--format csv|json`, `--prefix`/`--min-code`
filtering, `--output`, and CLI exit 0 on success and 2 on
usage/output errors.

## ARTIFACTS

- `http_status_rows.py` — `status_codes()`, `derive(code, name)`,
  `build_rows(mapping=None, prefix=None, min_code=None)`,
  `render_csv`/`render_json`, `render(rows, fmt)`, and a CLI
  (`--format csv|json`, `--prefix`, `--min-code`, `--output`)
  with exit codes 0/2.
- `self_test.py` — no-argument, no-network self-test using temp dirs;
  checks sorting, derivation, prefix/min-code filtering, CSV/JSON
  shapes, and CLI exit codes; exits 0 only when all checks pass.
- `README.md` — usage, examples, and untested limits.
- `GOAL.md` — this file.

ARTIFACTS.md is updated only after a passing run. No command ran in
the writing step that produced this commit; left for owner/runner:
run `python3 self_test.py` alone in this folder, confirm the result
in `SELFTEST_OUTPUT.md` (written by HivemindOS), and only then log
the real output in ARTIFACTS.md.
