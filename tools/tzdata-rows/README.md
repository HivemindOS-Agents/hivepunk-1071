# tzdata-rows

Stdlib-only, offline Python tool that lists time zones from
`zoneinfo.available_timezones()` sorted by name, and emits
rows as CSV or JSON.

Columns, all derivable without network:

- `name` — IANA zone name, e.g. `America/New_York`, `UTC`
- `region` — first path segment, e.g. `America` for
  `America/New_York`, `Etc` for `Etc/UTC`. The bare name
  `UTC` gets region `UTC`. Other names without a `/`
  (e.g. `EST5EDT`, `CET`, `GMT`) get a null region
  (empty CSV cell, JSON `null`).

CSV columns are `name,region`;
JSON is `{"count": N, "rows": [rows...]}` with the same fields.
Rows are sorted by `name` and de-duplicated by name.

## Usage

~~~
python3 tzdata_rows.py [--format csv|json] [--prefix PREFIX] [--region REGION] [--exact NAME] [--output PATH]
python3 tzdata_rows.py --format json --output zones.json
python3 tzdata_rows.py --region America --prefix America/Ch
python3 tzdata_rows.py --exact=UTC
~~~

- `--format csv|json` — default `csv`. Also `--format=json`.
- `--prefix PREFIX` — keep only names starting with `PREFIX`,
  case-sensitively. Also `--prefix=America/`.
- `--region REGION` — keep only rows whose derived region
  equals `REGION` exactly, case-sensitively (e.g. `America`,
  `Europe`, `UTC`, `Etc`). Also `--region=Europe`.
- `--exact NAME` — keep only the row whose name equals `NAME`
  exactly. Also `--exact=UTC`.
- `--output PATH` — write to a file (UTF-8) instead of stdout.

All given filters are AND-combined. Exit `0` on success, `2`
on usage errors or unwritable output.

Example CSV output (abbreviated; exact rows vary by platform/tzdata):

~~~
name,region
America/New_York,America
EST5EDT,
Europe/London,Europe
UTC,UTC
~~~

Example JSON (real output is indented, sorted keys):

~~~
{"count": 1, "rows": [{"name": "UTC", "region": "UTC"}]}
~~~

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs
for CLI output files, checks region derivation and filtering
with injected fake entries (strings, dicts, pairs, mappings)
for exact determinism, plus adaptive real-interpreter checks
against the host `zoneinfo.available_timezones()`, CSV/JSON
shapes, both `--flag value` and `--flag=value` forms, and CLI
exit codes 0/2. It exits 0 only when all checks pass.
Programmatic use: `build_rows(entries=None, prefix=None,
region=None, exact=None)`, `filter_rows`, `derive_region`,
`render_csv`/`render_json`, `render(rows, fmt)`.

## Untested limits

- Output reflects the running interpreter/platform's tzdata
  via `zoneinfo.available_timezones()`; zone sets differ
  across hosts and tzdata versions, and the list may be
  empty if no tzdata source is found. Deterministic only
  for a fixed interpreter/platform.
- Region is a purely syntactic first-segment derivation; it
  does not validate zones against IANA metadata, and bare
  names other than `UTC` (and `Etc/UTC` whose region is
  `Etc`) have no region. There is no filter for null region.
- No offsets, DST rules, or abbreviations are included.
- No run was executed in the writing step that produced this
  commit; the real result is HivemindOS's post-commit
  `SELFTEST_OUTPUT.md`.
