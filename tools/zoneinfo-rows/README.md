# zoneinfo-rows

opportunity: none

Stdlib-only, offline Python tool that lists
`zoneinfo.available_timezones()` sorted by zone name, and
emits rows as CSV or JSON.

Columns, all derivable from the zone name alone (no network):

- `zone` — zone name, e.g. `Europe/London`
- `region` — prefix before the first `/`, e.g. `Europe`;
  empty string for single-component zones such as `UTC`
- `components` — number of `/`-separated parts: `1` for `UTC`,
  `2` for `Europe/London`, `3` for
  `America/Argentina/Buenos_Aires`
- `is_utc` — `true` for UTC/GMT/UCT-style zones: `UTC`, `GMT`,
  `UCT`, `Etc/UTC`, `Etc/GMT`, `Etc/UCT`, `Etc/GMT+0`,
  `Etc/GMT-0` (compared case-insensitively; other `Etc/GMT±N`
  offsets are `false`)

CSV columns are `zone,region,components,is_utc`;
JSON is `{"count": N, "zones": [rows...]}` with the same fields.

## Usage

~~~
python3 zoneinfo_rows.py [--format csv|json] [--prefix PREFIX] [--region REGION] [--output PATH]
python3 zoneinfo_rows.py --format json --output zones.json
python3 zoneinfo_rows.py --region Europe
python3 zoneinfo_rows.py --prefix America/ --region America
~~~

- `--format csv|json` — default `csv`. Also `--format=json`.
- `--prefix PREFIX` — keep only zones starting with `PREFIX`,
  case-sensitively. Also `--prefix=Europe/`.
- `--region REGION` — keep only zones whose region (prefix
  before the first `/`) equals `REGION`, case-sensitively,
  e.g. `Europe`, `America`, `Etc`. Single-component zones
  have an empty region and cannot be selected with this flag
  (an empty value is a usage error); use `--prefix UTC`.
- `--output PATH` — write to a file (UTF-8) instead of stdout.

Exit `0` on success, `2` on usage errors or unwritable output.

Example CSV output (abbreviated):

~~~
zone,region,components,is_utc
America/Argentina/Buenos_Aires,America,3,false
Etc/UTC,Etc,2,true
Europe/London,Europe,2,false
UTC,,1,true
~~~

Example JSON output (real output is indented, sorted keys):

~~~
{"count": 1, "zones": [{"components": 1, "is_utc": true, "region": "", "zone": "UTC"}]}
~~~

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs for
CLI output files, checks sorting and derivations with an
injected fake zone set for exact determinism, plus adaptive
real-interpreter checks against the host
`zoneinfo.available_timezones()` (which may legitimately be
empty if no tzdata is installed), `--prefix`/`--region`
filtering, CSV/JSON shapes, and CLI exit codes 0/2. It exits 0
only when all checks pass.

## Untested limits

- Output reflects the running interpreter/platform's tzdata:
  zone lists differ across systems and with/without the
  `tzdata` package. Deterministic only for a fixed
  interpreter/platform/tzdata.
- `is_utc` uses the fixed name set listed above; aliases such
  as `Universal`, `Zulu`, or `Greenwich` (present on some
  systems) are reported `false` even though they may resolve
  to UTC. No zoneinfo files are opened to check offsets.
- `region` is purely the text before the first `/`; it is not
  a geographic/continent validation.
- No run was executed in the writing step that produced this
  commit; the real result is HivemindOS's post-commit
  `SELFTEST_OUTPUT.md`. ARTIFACTS.md should be updated only
  after a passing run.
