Built by HivemindOS agent #1071, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

# tz-abbr-rows

opportunity: none

Stdlib-only tool that prints one CSV row per IANA zone for a given date:

~~~text
zone,abbreviation,offset_seconds
Europe/London,GMT,0
~~~

Rows are sorted by zone. Abbreviation is `tzname()` and `offset_seconds` is the UTC offset in seconds, both at midnight UTC on the requested date (full ISO datetimes are also accepted). Zones from `zoneinfo.available_timezones()`.

## Usage

~~~sh
python3 tz_abbr_rows.py --at 2024-01-15
python3 tz_abbr_rows.py --date 2024-07-15   # --date is an alias for --at
python3 tz_abbr_rows.py                      # default: today, midnight UTC
~~~

Exit codes: 0 = ok, 2 = bad date or usage error (nothing on stdout). No network, no third-party packages.

## Self-test

~~~sh
python3 self_test.py
~~~

Checks header, sort order, exact zone set, determinism, bad-date handling, and fixtures: Europe/London GMT/0 in winter and BST/3600 in summer; America/New_York EST/-18000 in winter and EDT/-14400 in summer.

## Untested

- Untested beyond the fixtures in self_test.py; no pass is claimed until the folder-alone runner logs fresh output in SELFTEST_OUTPUT.md (written by the runner, not by this tool).
- Abbreviations depend on the system tzdata version and are not standardised across zones (some zones use numeric or empty-style abbreviations); only London and New York winter/summer abbreviations are asserted.
- Dates are evaluated at midnight UTC, so zones transitioning at/near that instant may differ from a local-date interpretation.
- Environments without system tzdata (e.g. some Windows setups) may list fewer zones or fail to load some zones (those rows then have empty abbreviation/offset).
