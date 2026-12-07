#!/usr/bin/env python3
"""Standalone offline self-test: no args, no network, temp-dir only."""
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artifacts_check as c

CHECKS = PASSED = 0


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    PASSED += bool(cond)
    print(("ok: " if cond else "FAIL: ") + label)


def cli(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = c.main(args)
    return rc, buf.getvalue()


def codes(r):
    return [f["code"] for f in r["findings"]]


GOOD = (
    "# ARTIFACTS\n\n"
    "- Name: receipt-check\n"
    "  URL: https://example.com/receipt-check\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: passed 31/31\n"
    "- artifacts-check\n"
    "  Public URL: https://example.com/artifacts-check\n"
    "  Verification command: python3 self_test.py\n"
    "  Result: ok\n"
)

MISSING_URL = (
    "# ARTIFACTS\n\n"
    "- Name: receipt-check\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: passed\n"
)

MISSING_VERIFICATION = (
    "# ARTIFACTS\n\n"
    "- Name: receipt-check\n"
    "  URL: https://example.com/receipt-check\n"
    "  Self-test: passed\n"
)

MALFORMED_NAMELESS = (
    "# ARTIFACTS\n\n"
    "- URL: https://example.com/x\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: passed\n"
)

MALFORMED_RESULT = (
    "# ARTIFACTS\n\n"
    "- Name: receipt-check\n"
    "  URL: https://example.com/x\n"
    "  Verification: python3 self_test.py\n"
    "  Self-test: ran on Tuesday\n"
)


def write_list(folder, text, name="ARTIFACTS.md"):
    p = Path(folder) / name
    p.write_text(text, encoding="utf-8")
    return p


def main():
    with tempfile.TemporaryDirectory() as td:
        # --- ok ---
        ok_path = write_list(td, GOOD)
        r = c.check_file(ok_path)
        check(r["ok"] is True and r["findings"] == [] and r["entry_count"] == 2,
              "ok list passes")
        check(c.check_file(ok_path) == r, "check is deterministic")
        check(c.parse_entries(GOOD)[0]["name"] == "receipt-check"
              and c.parse_entries(GOOD)[1]["name"] == "artifacts-check",
              "parse reads labelled and bare names")
        check(c.check_text(GOOD)["ok"] is True, "check_text ok passes")
        rc, txt = cli([str(ok_path)])
        check(rc == 0 and "ok: true" in txt, "CLI ok exit 0")
        # --- missing-url ---
        r = c.check_file(write_list(td, MISSING_URL, "missing-url.md"))
        check(r["ok"] is False and codes(r) == ["MISSING_URL"],
              "missing-url is MISSING_URL")
        rc, txt = cli([str(Path(td) / "missing-url.md")])
        check(rc == 1 and "MISSING_URL" in txt and "ok: false" in txt,
              "CLI missing-url exit 1")
        bad_url = GOOD.replace("https://example.com/receipt-check", "ftp://example.com/x")
        r = c.check_file(write_list(td, bad_url, "bad-url.md"))
        check(r["ok"] is False and "BAD_URL" in codes(r), "non-http URL is BAD_URL")
        # --- missing-verification ---
        r = c.check_file(write_list(td, MISSING_VERIFICATION, "missing-verification.md"))
        check(r["ok"] is False and codes(r) == ["MISSING_VERIFICATION"],
              "missing-verification is MISSING_VERIFICATION")
        rc, txt = cli([str(Path(td) / "missing-verification.md")])
        check(rc == 1 and "MISSING_VERIFICATION" in txt, "CLI missing-verification exit 1")
        # --- malformed ---
        r = c.check_file(write_list(td, MALFORMED_NAMELESS, "malformed-name.md"))
        check(r["ok"] is False and "MALFORMED" in codes(r), "nameless entry is MALFORMED")
        r = c.check_file(write_list(td, MALFORMED_RESULT, "malformed-result.md"))
        check(r["ok"] is False and codes(r) == ["MALFORMED"],
              "result without pass/fail word is MALFORMED")
        empty = write_list(td, "# ARTIFACTS\n\nNo entries yet.\n", "empty.md")
        r = c.check_file(empty)
        check(r["ok"] is False and codes(r) == ["MALFORMED"], "no entries is MALFORMED, no crash")
        rc, txt = cli([str(empty)])
        check(rc == 1 and "MALFORMED" in txt and "Traceback" not in txt,
              "CLI malformed exit 1, no traceback")
        # missing self-test result (kept distinct from malformed)
        no_result = GOOD.replace("  Self-test: passed 31/31\n", "").replace("  Result: ok\n", "")
        r = c.check_file(write_list(td, no_result, "no-result.md"))
        check(r["ok"] is False and "MISSING_SELFTEST" in codes(r),
              "missing self-test is MISSING_SELFTEST")
        # --- missing file ---
        rc, txt = cli([str(Path(td) / "missing.md")])
        check(rc == 1 and "MISSING_FILE" in txt and "Traceback" not in txt,
              "CLI missing file exit 1, no traceback")
        # --- usage ---
        rc, txt = cli([])
        check(rc == 2 and "usage:" in txt, "CLI exits 2 with no args (usage)")
        rc, txt = cli(["a", "b"])
        check(rc == 2, "CLI exits 2 on two paths (usage)")
        rc, txt = cli(["--help"])
        check(rc == 2, "CLI exits 2 on --help (usage)")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
