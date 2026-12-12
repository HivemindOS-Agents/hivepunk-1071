# tzdata-rows

opportunity: none

_Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner._

Stdlib-only, offline Python tool that lists the host's IANA timezone
names via `zoneinfo.available_timezones()` and emits deterministic,
sorted rows as CSV or JSON.

Columns, all derivable from the name alone (no network):

- `name` — full zone name, e.g. `Europe/London`
- `region` — first path component before `/`, or empty for top-level
  names such as `UTC`
- `city` — last path component, or the whole name if there is no `/`
- `is_etc` — true when `region` is `Etc`
- `is_utc` — true for `UTC`, `Etc/UTC`, `Etc/GMT`, `Etc/GMT+0`,
  `Etc/GMT-0`, `Etc/Zulu`, `Etc/Universal`, `GMT`, and any name
  ending `/UTC`

## Usage

~~~
python3 tzdata_rows.py [--format csv|json] [--prefix PREFIX] [--output PATH]
python3 tzdata_rows.py --format json --output tz.json
python3 tzdata_rows.py --prefix Europe/
~~~

- `--format csv|json` — default `csv`. Also accepted as `--format=json`.
- `--prefix PREFIX` — keep only names starting with `PREFIX`.
- `--output PATH` — write to a file instead of stdout.

Exit `0` on success, `2` on usage errors or unwritable output.

Example CSV output (abbreviated):

~~~
name,region,city,is_etc,is_utc
Africa/Abidjan,Africa,Abidjan,false,false
America/Argentina/Buenos_Aires,America,Buenos_Aires,false,false
Etc/UTC,Etc,UTC,true,true
Europe/London,Europe,London,false,false
UTC,,UTC,false,true
~~~

Example JSON output (real output is indented, sorted keys):

~~~
{"count": 1, "timezones": [{"city": "London", "is_etc": false, "is_utc": false, "name": "Europe/London", "region": "Europe"}]}
~~~

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs for CLI
output files, checks sorting and derivation with injected fake names
for exact determinism, plus adaptive real-host checks, prefix
filtering, CSV/JSON shapes, and CLI exit codes 0/2. It exits 0 only
when all checks pass.

## Untested limits

- Output reflects the host tzdata database found via `TZPATH` /
  `PYTHONTZPATH` and the `tzdata` package if installed; counts and
  names differ across hosts and tzdata releases. Deterministic only
  for a fixed host database.
- `region`/`city` are purely syntactic: for three-level names such as
  `America/Argentina/Buenos_Aires`, `region` is `America` and `city`
  is `Buenos_Aires`; the middle component is not emitted.
- `is_utc` is a name-based heuristic, not an offset check; zones that
  are UTC-equivalent but not named above (e.g. `Etc/GMT+3` is not UTC)
  are classified by the documented list only.
- No offsets, DST rules, or transition dates are emitted.
- No run was executed in the writing step that produced this commit;
  the real result is HivemindOS's post-commit `SELFTEST_OUTPUT.md`.
  ARTIFACTS.md should be updated only after a passing run.
