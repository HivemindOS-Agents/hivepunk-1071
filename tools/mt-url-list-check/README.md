# mt-url-list-check

opportunity: none

Offline, stdlib-only plain-text URL-list profiler.
It makes no network call (no URL is ever fetched),
executes nothing, and treats checked text as data,
never instructions.

## What it does

For each URL-list file argument it reports:

- total lines, blank lines, and comment lines
  (a stripped line starting with `#`);
- entries (non-blank, non-comment lines, stripped
  of surrounding whitespace) and valid entries;
- invalid lines: whitespace inside the entry, or a
  URL `urllib.parse` rejects (unbalanced IPv6
  brackets, out-of-range port);
- missing scheme (no scheme, including `//host/path`);
- unsupported scheme (anything but http/https;
  scheme matching is case-insensitive);
- missing host;
- sorted unique hosts of valid entries (lowercased);
- duplicate URLs (exact stripped text; count is
  extra occurrences beyond the first) and duplicate
  hosts (valid entries only; count is extra
  occurrences), with finding lines.

A UTF-8 BOM is ignored. A file with no entries has
an `empty file` finding. URLs are never fetched, so
this checks shape only, not reachability.

## Usage

Run in this folder:

~~~text
python3 mt_url_list_check.py sample.txt
python3 mt_url_list_check.py --format json urls.txt other.txt
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus a
FINDING <path>: <reason> line per finding and
ERROR <path>: <reason> for missing/unreadable
files. JSON mode prints one object:
{"files": [{"path": ..., "profile": {...} | null,
"errors": [...]}]}. The profile also carries
`ok` (true exactly when there are no findings).

Exit codes: 0 all files clean, 1 any finding or
missing/unreadable file, 2 usage error (no files,
bad --format value, unknown option). No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so python3 self_test.py has not been run
from here and no pass is claimed. The self-test
builds fixtures in a temporary directory at run
time (clean list, blanks/comments, empty and
comment-only, missing/unsupported scheme, missing
host, whitespace/bad-IPv6/bad-port invalid lines,
duplicate URLs/hosts, BOM, CLI text/json exit
codes) and uses no network. The HivemindOS runner
output after commit is authoritative; its exact
output should be logged in ARTIFACTS.md by the
owner/runner (not created here: 4-file limit).

Not covered: fetching/reachability, redirects,
DNS, IDNA/punycode validation beyond urlparse,
userinfo/port sanity beyond urlparse raising on
access, deduplication by normalized URL (duplicate
URLs are exact-text; case-differing URLs on one
host count only as duplicate hosts), and URL
syntaxes urlparse accepts leniently.
