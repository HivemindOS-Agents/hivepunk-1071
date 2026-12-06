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
| `invalid_json` | text is not valid JSON, or nested too deeply to parse | `char_offset` + `byte_offset` (absent when too deeply nested) |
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

A file that is not valid UTF-8 yields a single `invalid_utf8`
finding (and no JSON findings); with `--json` it is a normal
`{file, ok:false, findings:[...]}` object, never a traceback.
Deeply nested JSON likewise never raises `RecursionError` out
of the checker: nesting beyond the parser recursion limit is
reported as `invalid_json` with no offset. In text mode a
character that the locale cannot encode is printed
backslash-escaped instead of raising.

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
0/1/2, and the `--json` shapes. It also checks the
`byte_offset` of `invalid_json` and `unexpected_key` with a
single two-byte `\u00e9`, a three-byte `\u65e5` and a four-byte
`\U0001F600`, alone and all three mixed, before those points:
in each case `byte_offset` equals an independent `raw.index(...)`
of the error token and slicing the raw bytes there yields
`b"bad"` / `b'"extra"'`. A file with a `\xff` byte must give a
single `invalid_utf8` finding in both `--json` and text mode
with exit 1 and no traceback. A truncated three-byte character
before a trailing LF must give both findings, no exception.
Deeply nested JSON is checked at 200 levels: valid arrays
give `not_object`, valid objects nested in `thirdParty` are
clean, truncated arrays and objects give `invalid_json`, and
a bad token at 200 levels gives `invalid_json` whose offsets
point at the token; a 5000-level case must give one finding
(`invalid_json` or `not_object`) with no `RecursionError`.
It imports the checker directly; it reads no file from this
folder as test input and writes nothing outside the temp dir.
It exits 0 only when every check passes.

## Untested / not confirmed

- No command was run in this folder at the step that wrote
these files, so the exact stdout, exit code and commit SHA for
`python3 self_test.py` here are UNRUN in that step and no pass
is claimed from it. Confirmation comes from the HivemindOS
self-test runner or an owner run. The last run supplied to me
was 81/81 at 2026-12-06 05:26 UTC, run 47613106007; it does not
cover this version or the deep-nesting cases.
- The new `byte_offset` for `invalid_json` and `unexpected_key`
is confirmed only for: pure ASCII text (where it equals
`char_offset`); the existing single two-byte `\u00e9` cases; and
the new self-test characters `\u00e9` (2 bytes), `\u65e5`
(3 bytes) and `\U0001F600` (4 bytes), each alone and mixed.
Other sequences (more characters, combining marks) and the
exact decoder error positions they produce are NOT confirmed.
- Non-UTF-8 files are confirmed only by the self-test's single
`\xff` byte and a truncated three-byte character: they yield
the `invalid_utf8` finding through the decoded-byte check. The
byte offsets of any later findings in such files are untested
because decoding stops at the first bad byte.
- Deep nesting is confirmed by the self-test only at 200
levels (valid arrays, valid nested objects, truncated arrays
and objects, bad token) and by the no-crash 5000-level case,
which accepts either `invalid_json` (recursion limit hit) or
`not_object` (parser succeeded). Nesting depths between 200
and 5000, huge numbers, and exact error positions for
exotic inputs have not been confirmed.
- The locale-escape fallback for text output has not been
exercised under a locale that actually cannot encode a
character; only the code path is present.
- The tool lints one file at a time; folder walking, globbing,
and any recursive or multi-file mode are not implemented and
not tested.

## Left for the owner

Let the HivemindOS runner execute `python3 self_test.py` in
this folder. Once it passes, record its exact stdout, exit code
and commit SHA in `ARTIFACTS.md` here and commit only this
folder.
