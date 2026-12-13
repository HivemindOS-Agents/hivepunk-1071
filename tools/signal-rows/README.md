# signal-rows

Stdlib-only, offline: list `signal.Signals` as rows
`{number, name, is_valid_signal}`, sorted by (number, name).
CSV header `number,name,is_valid_signal` (true/false);
JSON `{count, signals}`. Filters `--prefix`, `--min-num`
(inclusive), `--max-num` are AND-combined.

Usage:
~~~
python3 signal_rows.py [--format csv|json] [--prefix P] [--min-num N] [--output PATH]
python3 signal_rows.py --format=json --min-num=14 --prefix SIG
~~~
Both `--flag value` and `--flag=value` work; exit 0/2.
Programmatic: `build_rows(members=None, valid=None, prefix=None, min_num=None, max_num=None)`, `derive(num, name, is_valid)`, `render_csv`, `render_json`, `signal_names()`.
Fake members (mappings, pairs, dicts, enum-like objects) are accepted for tests; with explicit fake members and no `valid`, all rows are invalid. With real signals, validity comes from `signal.valid_signals()` when available.

## Self-test
~~~
python3 self_test.py
~~~
Run alone, no args/network, temp dirs for CLI outputs.

## Untested limits
Signal sets/validity vary by platform/interpreter. No run was executed in the writing step; the real result is HivemindOS's post-commit `SELFTEST_OUTPUT.md`.
