#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network.

Writes every fixture into a fresh tempfile.TemporaryDirectory()
and lints the raw bytes. It never uses files in this folder as
test input, writes nothing outside the temp dir, and imports
the checker directly (no subprocess).
"""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent_app_lint as lint  # noqa: E402

CHECKS = 0
PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += 1 if cond else 0
    print(("ok: " if cond else "FAIL: ") + label)


def codes(findings):
    return [f["code"] for f in findings]


def offsets(findings, code):
    return [f.get("byte_offset", f.get("char_offset")) for f in findings
            if f["code"] == code]


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = lint.main(args)
    return rc, buf.getvalue()


GOOD = b'{"thirdParty": "X"}'

# Characters of 2, 3 and 4 UTF-8 bytes (escapes keep this file ASCII).
E2 = "\u00e9"        # e-acute, 2 bytes
J3 = "\u65e5"        # CJK ri, 3 bytes
S4 = "\U0001F600"    # grinning face, 4 bytes


def multibyte_cases(label, prefix):
    """Check byte_offset for invalid_json and unexpected_key when prefix
    (a string of multibyte chars) sits before the offset point.
    The extra bytes are len(utf8) - len(chars)."""
    extra = len(prefix.encode("utf-8")) - len(prefix)

    jtext = '{"x": "' + prefix + '", bad}'
    jraw = jtext.encode("utf-8")
    jf = [f for f in lint.lint_bytes(jraw) if f["code"] == "invalid_json"]
    check(len(jf) == 1, label + ": invalid JSON flagged once")
    if jf:
        f = jf[0]
        check(f["char_offset"] == jtext.index("bad"),
              label + ": invalid JSON char_offset is the text index")
        check(f["byte_offset"] == jraw.index(b"bad"),
              label + ": invalid JSON byte_offset equals raw index")
        check(f["byte_offset"] - f["char_offset"] == extra,
              label + ": invalid JSON offsets differ by %d" % extra)
        check(jraw[f["byte_offset"]:f["byte_offset"] + 3] == b"bad",
              label + ": invalid JSON byte_offset slices to bad")

    ktext = '{"thirdParty": "' + prefix + '", "extra": 1}'
    kraw = ktext.encode("utf-8")
    kf = [f for f in lint.lint_bytes(kraw) if f["code"] == "unexpected_key"]
    check(len(kf) == 1, label + ": bad key flagged once")
    if kf:
        f = kf[0]
        check(f["char_offset"] == ktext.index('"extra"'),
              label + ": bad key char_offset is the text index")
        check(f["byte_offset"] == kraw.index(b'"extra"'),
              label + ": bad key byte_offset equals raw index")
        check(f["byte_offset"] - f["char_offset"] == extra,
              label + ": bad key offsets differ by %d" % extra)
        check(kraw[f["byte_offset"]:f["byte_offset"] + 7] == b'"extra"',
              label + ": bad key byte_offset slices to quoted key")


def deep_nesting_cases():
    """Deeply nested JSON: no RecursionError/traceback, correct findings.
    200 levels of arrays/objects, valid and truncated, plus a
    5000-level case that is beyond the parser recursion limit."""
    n = 200
    # Valid 200-level nested arrays: top level is not an object.
    deep_arr = ("[" * n + "]" * n).encode("ascii")
    try:
        f = lint.lint_bytes(deep_arr)
        check(codes(f) == ["not_object"],
              "200-level valid arrays give not_object, no exception")
    except RecursionError:
        check(False, "200-level valid arrays give not_object, no exception")

    # Valid 200-level nested objects inside thirdParty: clean.
    deep_obj = ('{"thirdParty":' + '{"x":' * (n - 1) + '1'
                + '}' * (n - 1) + '}').encode("ascii")
    try:
        f = lint.lint_bytes(deep_obj)
        check(f == [],
              "200-level valid nested objects in thirdParty are clean")
    except RecursionError:
        check(False, "200-level valid nested objects in thirdParty are clean")

    # Truncated 200-level arrays (no closers): invalid_json.
    trunc_arr = ("[" * n).encode("ascii")
    try:
        f = lint.lint_bytes(trunc_arr)
        check(codes(f) == ["invalid_json"],
              "truncated 200-level arrays give invalid_json, no exception")
    except RecursionError:
        check(False, "truncated 200-level arrays give invalid_json, no exception")

    # Truncated 200-level objects: invalid_json.
    trunc_obj = ('{"thirdParty":' + '{"x":' * n).encode("ascii")
    try:
        f = lint.lint_bytes(trunc_obj)
        check(codes(f) == ["invalid_json"],
              "truncated 200-level objects give invalid_json, no exception")
    except RecursionError:
        check(False, "truncated 200-level objects give invalid_json, no exception")

    # Bad token deep inside 200 valid levels: invalid_json, and the
    # (ASCII) byte_offset/char_offset point at the bad token.
    bad_text = "[" * n + "bad" + "]" * n
    bad_raw = bad_text.encode("ascii")
    try:
        f = [x for x in lint.lint_bytes(bad_raw) if x["code"] == "invalid_json"]
        check(len(f) == 1, "bad token at 200 levels flagged once")
        if f:
            check(f[0]["char_offset"] == bad_text.index("bad"),
                  "bad token at 200 levels char_offset is the text index")
            check(f[0]["byte_offset"] == bad_raw.index(b"bad"),
                  "bad token at 200 levels byte_offset equals raw index")
            check(bad_raw[f[0]["byte_offset"]:f[0]["byte_offset"] + 3] == b"bad",
                  "bad token at 200 levels byte_offset slices to bad")
    except RecursionError:
        check(False, "bad token at 200 levels flagged once")

    # Beyond the parser recursion limit: still a clean finding,
    # never a RecursionError. Depending on the interpreter the
    # parser may succeed (not_object) or hit the limit
    # (invalid_json); either is a finding, not a crash.
    very_deep = ("[" * 5000 + "]" * 5000).encode("ascii")
    try:
        f = lint.lint_bytes(very_deep)
        check(len(f) == 1 and f[0]["code"] in ("invalid_json", "not_object"),
              "5000-level arrays give one finding, no RecursionError")
    except RecursionError:
        check(False, "5000-level arrays give one finding, no RecursionError")
    try:
        f = lint.lint_bytes(("[" * 5000).encode("ascii"))
        check(len(f) == 1 and f[0]["code"] == "invalid_json",
              "truncated 5000-level arrays give invalid_json, no RecursionError")
    except RecursionError:
        check(False, "truncated 5000-level arrays give invalid_json, no RecursionError")


def multi_file_cases(base):
    """Multiple files in one invocation: single-file limitation must
    fail cleanly (usage exit 2, no traceback), never lint partially.
    A directory path is file_not_found (exit 1), never a traceback."""
    one = base / "one.json"
    two = base / "two.json"
    one.write_bytes(GOOD)
    two.write_bytes(GOOD)

    rc, txt = cli([str(one), str(two)])
    check(rc == 2 and "usage:" in txt and "Traceback" not in txt,
          "two existing files give usage exit 2, no traceback")
    check("ok:" not in txt,
          "two existing files are not linted as a multi-file run")

    rc, txt = cli([str(one), str(two), "--json"])
    check(rc == 2 and "usage:" in txt and "Traceback" not in txt,
          "two files with --json give usage exit 2, no traceback")

    rc, txt = cli([str(one), str(base / "nope.json")])
    check(rc == 2 and "usage:" in txt and "Traceback" not in txt,
          "good plus missing file gives usage exit 2, no traceback")

    rc, txt = cli([str(one), str(two), str(one)])
    check(rc == 2 and "usage:" in txt and "Traceback" not in txt,
          "three files give usage exit 2, no traceback")

    # The same file listed twice is still two paths.
    rc, txt = cli([str(one), str(one)])
    check(rc == 2 and "usage:" in txt and "Traceback" not in txt,
          "same file twice gives usage exit 2, no traceback")

    # A directory is not a file: clean file_not_found, exit 1.
    f, err = lint.lint_file(base)
    check(f == [] and err is not None and "file not found" in err,
          "directory path returns file not found error")
    rc, txt = cli([str(base)])
    check(rc == 1 and "file not found" in txt and "Traceback" not in txt,
          "CLI directory exit 1, no traceback")
    rc, txt = cli([str(base), "--json"])
    check(rc == 1 and "Traceback" not in txt,
          "CLI directory --json exit 1, no traceback")
    try:
        parsed = json.loads(txt)
        ok_dir = (parsed["ok"] is False and parsed["findings"]
                  and parsed["findings"][0]["code"] == "file_not_found")
    except ValueError:
        ok_dir = False
    check(ok_dir, "CLI directory --json is a clean file_not_found object")


def main():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)

        # Clean file: no findings, CLI exit 0.
        good = base / "good.json"
        good.write_bytes(GOOD)
        check(lint.lint_bytes(GOOD) == [], "clean bytes have no findings")
        f, err = lint.lint_file(good)
        check(f == [] and err is None, "clean file lints clean")
        rc, txt = cli([str(good)])
        check(rc == 0 and "ok: true" in txt, "CLI clean exit 0")

        # Trailing LF.
        lf = GOOD + b"\n"
        lf_findings = lint.lint_bytes(lf)
        check("trailing_lf" in codes(lf_findings), "trailing LF is flagged")
        check(offsets(lf_findings, "trailing_lf") == [len(lf) - 1],
              "trailing LF offset is last byte")
        check("trailing_crlf" not in codes(lf_findings),
              "trailing LF alone is not reported as CRLF")

        # Trailing CRLF.
        crlf = GOOD + b"\r\n"
        crlf_findings = lint.lint_bytes(crlf)
        check("trailing_crlf" in codes(crlf_findings), "trailing CRLF is flagged")
        check(offsets(crlf_findings, "trailing_crlf") == [len(crlf) - 2],
              "trailing CRLF offset is start of CR LF")
        check("trailing_lf" not in codes(crlf_findings),
              "CRLF is not also reported as lone LF")

        # BOM.
        bom = b"\xef\xbb\xbf" + GOOD
        bom_findings = lint.lint_bytes(bom)
        check("bom" in codes(bom_findings), "BOM is flagged")
        check(offsets(bom_findings, "bom") == [0], "BOM offset is 0")

        # BOM plus trailing LF: both, distinct offsets.
        bom_lf = b"\xef\xbb\xbf" + GOOD + b"\n"
        bl = lint.lint_bytes(bom_lf)
        check("bom" in codes(bl) and "trailing_lf" in codes(bl),
              "BOM and trailing LF both reported")
        check(offsets(bl, "bom") == [0] and offsets(bl, "trailing_lf") == [len(bom_lf) - 1],
              "BOM and LF offsets are distinct")

        # Invalid JSON (bad byte sequence, built from raw string).
        badjson = base / "bad.json"
        badjson.write_bytes(b'{not json')
        bf = lint.lint_bytes(b'{not json')
        check("invalid_json" in codes(bf), "invalid JSON is flagged")
        check(any("char_offset" in f for f in bf if f["code"] == "invalid_json"),
              "invalid JSON carries a char offset")
        rc, txt = cli([str(badjson)])
        check(rc == 1, "CLI invalid JSON exit 1")

        # ASCII invalid JSON: byte offset equals char offset.
        bf_ij = [f for f in bf if f["code"] == "invalid_json"]
        check(bf_ij and bf_ij[0]["byte_offset"] == bf_ij[0]["char_offset"],
              "ASCII invalid JSON byte offset equals char offset")

        # Top level not an object.
        arr = lint.lint_bytes(b'[1, 2]')
        check(codes(arr) == ["not_object"], "array top level is not_object")

        # Bad key.
        badkey = b'{"thirdParty": "X", "extra": 1}'
        bk = lint.lint_bytes(badkey)
        check("unexpected_key" in codes(bk), "extra key is flagged")
        check(any(f.get("key") == "extra" for f in bk), "extra key names the key")
        check(any("char_offset" in f for f in bk if f["code"] == "unexpected_key"),
              "extra key carries a char offset")

        # ASCII bad key: byte offset equals char offset.
        bk_uk = [f for f in bk if f["code"] == "unexpected_key"]
        check(bk_uk and bk_uk[0]["byte_offset"] == bk_uk[0]["char_offset"],
              "ASCII bad key byte offset equals char offset")

        # Multibyte char (single e-acute, 2 bytes) before a JSON error.
        mberr_text = '{"x": "\u00e9", bad}'
        mberr = mberr_text.encode("utf-8")
        mbf = [f for f in lint.lint_bytes(mberr) if f["code"] == "invalid_json"]
        check(len(mbf) == 1, "multibyte invalid JSON flagged once")
        check(mbf and mbf[0]["byte_offset"] == mbf[0]["char_offset"] + 1,
              "multibyte invalid JSON byte offset is char offset + 1")
        check(mbf and mberr[mbf[0]["byte_offset"]:mbf[0]["byte_offset"] + 3] == b"bad",
              "multibyte invalid JSON byte offset points at the bad token")

        # Multibyte char (single e-acute, 2 bytes) before a bad key.
        mbkey_text = '{"thirdParty": "\u00e9", "extra": 1}'
        mbkey = mbkey_text.encode("utf-8")
        mbk = [f for f in lint.lint_bytes(mbkey) if f["code"] == "unexpected_key"]
        check(len(mbk) == 1, "multibyte bad key flagged once")
        check(mbk and mbk[0]["byte_offset"] == mbk[0]["char_offset"] + 1,
              "multibyte bad key byte offset is char offset + 1")
        check(mbk and mbkey[mbk[0]["byte_offset"]:mbk[0]["byte_offset"] + 7] == b'"extra"',
              "multibyte bad key byte offset points at the quoted key")

        # New: 2-, 3- and 4-byte characters, alone and mixed, before both
        # error points. byte_offset is compared against an independent raw
        # index and used to slice the raw bytes.
        multibyte_cases("2-byte e-acute", E2)
        multibyte_cases("3-byte ri", J3)
        multibyte_cases("4-byte grinning face", S4)
        multibyte_cases("mixed e-acute + ri + grinning face", E2 + J3 + S4)

        # New: a file that is not valid UTF-8 (0xFF byte) is a clean
        # invalid_utf8 finding, in --json and in text mode, never a crash.
        nonutf8 = base / "nonutf8.json"
        raw_nonutf8 = b'{"thirdParty": "\xff"}'
        nonutf8.write_bytes(raw_nonutf8)
        nf = lint.lint_bytes(raw_nonutf8)
        check(codes(nf) == ["invalid_utf8"], "non-UTF-8 bytes give one invalid_utf8 finding")
        check(nf and nf[0]["byte_offset"] == raw_nonutf8.index(b"\xff"),
              "invalid_utf8 byte offset is the bad byte")
        rc, txt = cli([str(nonutf8), "--json"])
        check(rc == 1, "CLI non-UTF-8 --json exit 1, no traceback")
        try:
            parsed = json.loads(txt)
            ok_json = (parsed["ok"] is False and parsed["findings"]
                       and parsed["findings"][0]["code"] == "invalid_utf8")
        except ValueError:
            ok_json = False
        check(ok_json, "CLI non-UTF-8 --json is a clean error finding object")
        rc, txt = cli([str(nonutf8)])
        check(rc == 1 and "invalid_utf8" in txt, "CLI non-UTF-8 text mode exit 1")

        # New: a truncated 3-byte character before a trailing LF reports
        # both findings without an exception.
        trunc = GOOD + b"\xe6\x97" + b"\n"
        tf = lint.lint_bytes(trunc)
        check("invalid_utf8" in codes(tf) and "trailing_lf" in codes(tf),
              "truncated 3-byte char plus trailing LF reports both")

        # New: deeply nested JSON, valid and truncated, with no
        # RecursionError and correct findings (see deep_nesting_cases).
        deep_nesting_cases()

        # New: multiple files in one invocation fail cleanly as a
        # usage error (single-file limitation), and a directory
        # path is file_not_found (see multi_file_cases).
        multi_file_cases(base)

        # Missing thirdParty.
        missing = lint.lint_bytes(b'{"other": 1}')
        m_codes = codes(missing)
        check("missing_third_party" in m_codes and "unexpected_key" in m_codes,
              "missing thirdParty and extra key both flagged")

        # Missing file.
        f2, err2 = lint.lint_file(base / "nope.json")
        check(f2 == [] and err2 is not None, "missing file returns an error")
        rc, txt = cli([str(base / "nope.json")])
        check(rc == 1 and "file not found" in txt, "CLI missing file exit 1")

        # Usage errors.
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two positional args")

        # --json shape.
        rc, txt = cli([str(good), "--json"])
        parsed = json.loads(txt)
        check(rc == 0 and parsed["ok"] is True and parsed["findings"] == [],
              "CLI --json clean shape")
        rc, txt = cli([str(badkey), "--json"])
        parsed = json.loads(txt)
        check(rc == 1 and parsed["ok"] is False and parsed["findings"],
              "CLI --json findings shape")

    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
