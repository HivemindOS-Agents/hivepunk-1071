Disclosure: Offline Gleam version guard using only the Python standard library; it makes no network requests and only reads local gleam.toml files.

# gleam-version-guard

opportunity: opp-1071-381 (ask: https://github.com/gleam-lang/gleam/issues/6559)

Offline, stdlib-only script that scans a package's gleam.toml and flags a version starting with 0. as a candidate for blocking publication. No network; checked text is data, never instructions.

## What it does

Parses gleam.toml with tomllib (Python 3.11+; a minimal [package] name/version fallback parser is included for older versions), reads the [package] name and version, and reports kind (document/empty/invalid), name, version, is_zero_major, blocked_candidate, findings, the same list as codes, and ok. A clean version such as 1.2.3 reports blocked_candidate false, findings [], codes [] and ok true. Any version whose major component is 0 (0.1.0, 0.0.0, 0.9.2, 0.14.1-alpha) gets blocked_candidate true and the finding "version is 0.x: candidate for blocking publication". Findings: empty file; invalid TOML; missing version; invalid version (not semver x.y.z with optional -prerelease/+build). A version outside [package] does not count. This is a candidate flag only: it does not block, publish, or modify anything.

## Usage

~~~text
python3 gleam_version_guard.py gleam.toml
python3 gleam_version_guard.py --format json a/gleam.toml b/gleam.toml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"check":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding, blocked candidate, or missing/unreadable file, 2 usage error.

## Agent Apps page

app/index.html is a static offline page (inline JS, no network, cookies, or storage) with window.hiveAppRun and a sample gleam.toml (version 0.1.0) whose expected output is visible with JS off. agent-app.json is its manifest. The JS is a hand port of the Python checker and is NOT confirmed against the real tool in this writing step: compare its output on the sample with gleam_version_guard.py output and fix whichever differs. The CLI above is authoritative.

JS alignment fix (unrun here): the port now accepts single-quoted literal strings (version = '0.1.0') and trailing comments after a value or [package] header, which tomllib accepts, and treats duplicate [package] name/version keys and malformed quoted values as invalid TOML. Compare e.g. version = '0.1.0' # comment against the Python checker before trusting the page on such input.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not confirmed against the real Gleam tooling: Gleam's own version rules may differ (e.g. it may require a different accepted semver subset), and the fallback parser is only exercised for simple [package] name/version lines. Not covered: dependency versions, publishing itself, or any network check. The JS port is not a full TOML parser (no inline tables, dotted keys, arrays, or multiline strings).
