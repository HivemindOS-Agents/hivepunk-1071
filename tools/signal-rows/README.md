# signal-rows

opportunity: none

Stdlib-only, offline Python tool that lists `signal.Signals`
members sorted numerically by signal number, and emits rows
as CSV or JSON.

Columns, all derivable without network:

- `number` — integer signal number, e.g. `2` for `SIGINT`
- `name` — signal name, e.g. `SIGINT`
- `is_valid_signal` — `true` when the number is in
  `signal.valid_signals()` (normalized to plain ints, whether
  the host returns ints or `Signals` members) when that
  function is available; `false` when unavailable/errors, and
  `false` for every row when a fake member set is injected
  without an explicit valid set

CSV columns are `number,name,is_valid_signal`;
JSON is `{"count": N, "signals": [rows...]}` with the same fields.
Sorting is numeric by `number`, with `name` as a deterministic
tie-break for duplicate numbers.

## Usage

~~~
python3 signal_rows.py [--format csv|json] [--prefix PREFIX] [--min-num N] [--output PATH]
python3 signal_rows.py --format json --output signals.json
python3 signal_rows.py --prefix SIGRT --min-num 34
~~~

- `--format csv|json` — default `csv`. Also `--format=json`.
- `--prefix PREFIX` — keep only names starting with `PREFIX`,
  case-sensitively. Also `--prefix=SIGINT`.
- `--min-num N` — keep only numbers `>= N` (integer, may be 0
  or negative). Also `--min-num=14`. Non-integer values exit 2.
- `--output PATH` — write to a file (UTF-8) instead of stdout.

Exit `0` on success, `2` on usage errors or unwritable output.

Example CSV output (abbreviated; exact rows vary by platform):

~~~
number,name,is_valid_signal
1,SIGHUP,true
2,SIGINT,true
15,SIGTERM,true
~~~

Example JSON output (real output is indented, sorted keys):

~~~
{"count": 1, "signals": [{"is_valid_signal": true, "name": "SIGINT", "number": 2}]}
~~~

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs for
CLI output files, checks numeric sorting and derivations with
injected fake signal sets (mapping, pairs, enum-like objects)
for exact determinism, plus adaptive real-interpreter checks
against the host `signal.Signals` and `signal.valid_signals()`
(when present), `--prefix`/`--min-num` filtering, CSV/JSON
shapes, and CLI exit codes 0/2. It exits 0 only when all checks pass.

## Untested limits

- Output reflects the running interpreter/platform's
  `signal.Signals` and `valid_signals()`; member sets and
  numbers differ across operating systems, and real-time
  signal members may appear/vary. Deterministic only for a
  fixed interpreter/platform.
- `is_valid_signal` reports membership in `valid_signals()`
  only; it does not test whether a signal can actually be
  sent/handled, and it is `false` for all rows on hosts where
  `valid_signals()` is unavailable or raises.
- Enum aliases of `Signals` are not listed separately:
  iteration over `Signals` yields canonical members only.
- No signal description text is included, to keep output
  identical for a given fake/real set.
- No run was executed in the writing step that produced this
  commit; the real result is HivemindOS's post-commit
  `SELFTEST_OUTPUT.md`. ARTIFACTS.md should be updated only
  after a passing run.
