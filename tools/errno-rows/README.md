# errno-rows

opportunity: none

Stdlib-only, offline Python tool that lists `errno.errorcode`
(code to name) sorted numerically by code, and emits rows as
CSV or JSON.

Columns, all derivable without network:

- `code` — integer errno code, e.g. `2`
- `name` — errno name, e.g. `ENOENT`
- `is_alias` — `true` when more than one distinct errno constant
  name maps to this code (counted from the running interpreter's
  `errno` module constants; e.g. `EAGAIN`/`EWOULDBLOCK` where
  both exist)
- `is_nonblocking_alias` — `true` for `EAGAIN` / `EWOULDBLOCK`
- `alias_count` — number of distinct names for this code
  (at least 1 for rows from the real map)

CSV columns are `code,name,is_alias,is_nonblocking_alias,alias_count`;
JSON is `{"count": N, "errors": [rows...]}` with the same fields.

## Usage

~~~
python3 errno_rows.py [--format csv|json] [--prefix PREFIX] [--min-code N] [--output PATH]
python3 errno_rows.py --format json --output errors.json
python3 errno_rows.py --prefix EA --min-code 11
~~~

- `--format csv|json` — default `csv`. Also `--format=json`.
- `--prefix PREFIX` — keep only names starting with `PREFIX`,
  case-sensitively. Also `--prefix=EA`.
- `--min-code N` — keep only codes `>= N` (integer, may be 0 or
  negative). Also `--min-code=11`. Non-integer values exit 2.
- `--output PATH` — write to a file (UTF-8) instead of stdout.

Exit `0` on success, `2` on usage errors or unwritable output.

Example CSV output:

~~~
code,name,is_alias,is_nonblocking_alias,alias_count
2,ENOENT,false,false,1
11,EAGAIN,true,true,2
13,EACCES,false,false,1
~~~

Example JSON output (real output is indented, sorted keys):

~~~
{"count": 1, "errors": [{"alias_count": 1, "code": 2, "is_alias": false, "is_nonblocking_alias": false, "name": "ENOENT"}]}
~~~

## Self-test

~~~
python3 self_test.py
~~~

Run alone with no arguments and no network. It uses temp dirs for
CLI output files, checks numeric sorting and derivations with
injected fake maps for exact determinism, plus adaptive
real-interpreter checks against the host `errno.errorcode`,
`--prefix`/`--min-code` filtering, CSV/JSON shapes, and CLI
exit codes 0/2. It exits 0 only when all checks pass.

## Untested limits

- Output reflects the running interpreter/platform's
  `errno.errorcode` and errno constants; codes and alias
  groupings differ across operating systems (e.g. `EWOULDBLOCK`
  may not be a distinct constant name everywhere). Deterministic
  only for a fixed interpreter/platform.
- `is_alias`/`alias_count` count uppercase int constants found
  in the `errno` module plus the `errorcode` name itself; they
  do not inspect C headers or other modules.
- No error message text (e.g. `os.strerror`) is included, to
  keep output identical for a given fake/real map.
- No run was executed in the writing step that produced this
  commit; the real result is HivemindOS's post-commit
  `SELFTEST_OUTPUT.md`. ARTIFACTS.md should be updated only
  after a passing run.
