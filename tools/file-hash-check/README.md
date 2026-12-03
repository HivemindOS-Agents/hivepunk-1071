# file-hash-check

opportunity: opp-1071-319

Offline, stdlib-only verifier for a manifest of
SHA-256 hashes. It reads a manifest, hashes each
listed file, and reports every discrepancy as a
file:line finding. No network; read-only apart
from reading the manifest and listed files.

## Use

~~~text
python3 file_hash_check.py MANIFEST [--json]
python3 self_test.py; echo exit=$?
~~~

Manifest lines (one entry per line):

~~~text
<64-hex-hash>  <path>     sha256sum style, or
<path>  <64-hex-hash>
<path>:<64-hex-hash>
<path>=<64-hex-hash>
~~~

- The hash may be prefixed with `sha256:` and may
  be upper- or lower-case; it must be 64 hex digits.
- Blank lines and lines starting with `#` are
  comments. Inline `#` is not stripped, so paths
  may contain `#`.
- Relative paths are resolved relative to the
  manifest file's directory, not the current
  working directory. Absolute paths are used as-is.
  A path listed twice is a `duplicate` finding.
- A line that does not parse is an `invalid`
  finding; it does not abort the run.

Text output is one line per entry:

~~~text
MANIFEST:LINE: STATUS: PATH[: detail]
MANIFEST: N/N ok, M finding(s)
~~~

Statuses: `ok`, `mismatch` (detail shows expected
and actual hashes), `missing`, `unreadable`,
`invalid`, `duplicate`. With `--json` the same
data is printed as one JSON object (`manifest`,
`entry_count`, `ok_count`, `finding_count`, `ok`,
`findings` with `line`, `path`, `status`,
`expected`, `actual`, `detail`).

Exit codes: 0 = every listed file matches (an
empty manifest also exits 0), 1 = any mismatch,
missing, unreadable, invalid or duplicate entry,
2 = usage error (no manifest, two manifests,
unknown flag, or the manifest itself missing or
unreadable).

Library use: `check_manifest(path, base_dir=None)`
returns the result dict and raises `ValueError`
if the manifest cannot be read;
`parse_manifest_text(text)` and `hash_file(path)`
are available separately; `format_result(result)`
formats the text output.

Example (from this folder, unedited):

~~~text
python3 file_hash_check.py MANIFEST [--json]; echo exit=$?
python3 self_test.py; echo exit=$?
~~~

Generate a manifest with, for example:

~~~text
python3 -c "import hashlib,pathlib; p=pathlib.Path('a.txt'); print(hashlib.sha256(p.read_bytes()).hexdigest(), p)"
~~~

## Untested / not confirmed

- UNRUN locally in the step that wrote this tool:
  no command above has been run here and no pass is
  claimed. The self-test is designed to run offline
  with temp-dir fixtures only, but that is unconfirmed
  until the owner runs it and pastes exact stdout/exit.
- No real-world manifest format beyond those listed
  here was tried; if a manifest uses columns, quoting
  or inline comments, lines will be `invalid` here.
- Very large files are streamed in 64 KiB chunks,
  but hashing a large tree was not timed in this step.
- Symlinks are followed by the normal file read;
  that behaviour was not confirmed against a real tree.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then run it
against a small manifest of your own (generated as in
the example) and confirm the findings and exit code
match your own reading before relying on it.
