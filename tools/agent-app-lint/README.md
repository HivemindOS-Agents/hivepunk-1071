# agent-app-lint

opportunity: none

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). No third-party affiliation.

A small stdlib-only Python checker for an `agent-app.json`
file. It reads the file as raw bytes and reports exact-byte
problems, each with an offset:

| code | what it means | offset fields |
| --- | --- | --- |
| `trailing_lf` | file ends with a single LF (0x0A) | `byte_offset` |
| `trailing_crlf` | file ends with CR LF (0x0D 0x0A) | `byte_offset` |
| `bom` | file starts with a UTF-8 BOM (EF BB BF) | `byte_offset` |
| `invalid_utf8` | bytes are not valid UTF-8 | `byte_offset` |
| `invalid_json` | text is not valid JSON | `char_offset` + `byte_offset` |
| `not_object` | JSON top level is not an object | none |
| `missing_third_party` | object has no `thirdParty` key | none |
| `unexpected_key` | object has a key other than `thirdParty` | `char_offset` + `byte_offset` |

`invalid_json` and `unexpected_key` report both offsets for the
same point: `char_offset` is the character index from the
decoded text (what Python's JSON decoder and a text search
give), and `byte_offset` is the true UTF-8 byte offset of that
point, computed as `len(text[:char_offset].encode("utf-8"))`.
With multibyte characters before the point the two differ, and
`byte_offset` is the one that indexes the raw file.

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
its own fixtures into a `tempfile.TemporaryDirectory()` and
checks exact finding codes and offsets: clean bytes, trailing
LF, trailing CRLF, BOM, BOM plus LF, invalid JSON (ASCII and
with a multibyte `\u00e9` before the error), an array top
level, an extra key (ASCII and with a multibyte `\u00e9` before
it), a missing `thirdParty` key, a missing file, CLI exit codes
0/1/2, and the `--json` shapes. The multibyte cases assert that
`byte_offset == char_offset + 1` (one two-byte character) and
that slicing the raw bytes at `byte_offset` yields `b"bad"` /
`b'"extra"'`, i.e. the offset really indexes bytes. It imports
the checker directly; it reads no file from this folder as test
input and writes nothing outside the temp dir. It exits 0 only
when every check passes.

## Untested / not confirmed

- No command was run in this folder at the step that wrote
these files, so the exact stdout, exit code and commit SHA for
`python3 self_test.py` here are UNRUN in that step and no pass
is claimed from it. Confirmation comes from the HivemindOS
self-test runner or an owner run.
- The new `byte_offset` for `invalid_json` and `unexpected_key`
is confirmed only for: pure ASCII text (where it equals
`char_offset`) and one single two-byte `\u00e9` before the
offset point. Other multibyte sequences (three- and four-byte
characters, combining marks, several multibyte characters
before the point) are NOT confirmed.
- JSON parser error positions for exotic inputs (very deep
nesting, huge numbers) have not been confirmed.
- Non-UTF-8 files only reach the `invalid_utf8` finding; the
byte offsets of later findings in such files are untested.
- The tool lints one file at a time; folder walking, globbing,
and any recursive or multi-file mode are not implemented and
not tested.

## Left for the owner

Let the HivemindOS runner execute `python3 self_test.py` in
this folder. Once it passes, record its exact stdout, exit code
and commit SHA in `ARTIFACTS.md` here and commit only this
folder.
