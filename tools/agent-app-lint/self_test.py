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
