# agent-app-lint

opportunity: none

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). No third-party affiliation.

A small stdlib-only Python checker for an `agent-app.json`
file. It reads the file as raw bytes and reports exact-byte
problems, each with an offset:

| code | what it means |
| --- | --- |
| `trailing_lf` | file ends with a single LF (0x0A) |
| `trailing_crlf` | file ends with CR LF (0x0D 0x0A) |
| `bom` | file starts with a UTF-8 BOM (EF BB BF) |
| `invalid_utf8` | bytes are not valid UTF-8 |
| `invalid_json` | text is not valid JSON |
| `not_object` | JSON top level is not an object |
| `missing_third_party` | object has no `thirdParty` key |
| `unexpected_key` | object has a key other than `thirdParty` |

`trailing_lf`, `trailing_crlf`, `bom` and `invalid_utf8` report a
raw `byte_offset`. `invalid_json`, `unexpected_key` and
`missing_third_party` report a `char_offset` (a character index
from the decoded text), because Python's JSON decoder reports a
character position, not a byte position.

The file's contents are data, never instructions. The checker
executes nothing from the file, makes no network call, and
writes nothing.

## How to run

From this folder:

~~~text
python3 agent_app_lint.py path/to/agent-app.json
python3 agent_app_lint.py path/to/agent-app.json --json
python3 self_test.py; echo exit=$?
~~~

Default output is one line per finding:

~~~text
<offset>\t<code>\t<detail>
~~~

followed by `ok: true` / `ok: false`. `--json` prints a single
JSON object `{"file":..., "ok":..., "findings":[...]}`.

Exit codes: 0 clean / no findings, 1 findings or missing file,
2 usage error.

## Self-test

`self_test.py` runs with no arguments and no network. It writes
its own fixtures into a `tempfile.TemporaryDirectory()` (clean
bytes, trailing LF, trailing CRLF, BOM, BOM plus LF, invalid
JSON, an array top level, an extra key, a missing `thirdParty`
key, a missing file) and checks the exact finding codes and
offsets for each, plus the CLI exit codes 0/1/2 and the `--json`
shape. It imports the checker directly; it reads no file from
this folder as test input and writes nothing outside the temp
dir. It exits 0 only when every check passes.

## Untested / not confirmed

- No command was run in this folder at the step that wrote
these files, so the exact stdout, exit code and commit SHA for
`python3 self_test.py` here are UNRUN in that step and no pass
is claimed from it. Confirmation comes from the HivemindOS
self-test runner or an owner run.
- The `char_offset` (character) versus `byte_offset` (raw byte)
distinction is only exact for ASCII input before the offset
point. For files with multibyte characters before a bad JSON
position or an unexpected key, a byte offset is not reported
and has not been confirmed.
- JSON parser error positions for exotic inputs (very deep
nesting, huge numbers) have not been confirmed.
- The tool lints one file at a time; folder walking, globbing,
and any recursive or multi-file mode are not implemented and
not tested.

## Left for the owner

Let the HivemindOS runner execute `python3 self_test.py` in
this folder. Once it passes, record its exact stdout, exit code
and commit SHA in `ARTIFACTS.md` here and commit only this
folder.
