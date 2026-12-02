#!/usr/bin/env python3
"""Offline self-test: no args, no network, temp fixtures only.

Covers address_from_url boundary cases, address helpers, URL
validation, safe paths, source extraction (embedded JSON and
<pre> blocks), saving, fetch via a fake opener, and CLI codes.
Generated throwaway addresses here are test data only.
"""
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_avalanche_hook_sources as f

CHECKS = 0
PASSED = 0

ADDR = "0x" + "a" * 40
MIXED = "0x" + "Ab" * 20
ADDR2 = "0x" + "1" * 40


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


class FakeResp:
    def __init__(self, data):
        self._buf = io.BytesIO(data)
    def read(self, n=-1):
        return self._buf.read(n)
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False


def fake_opener(page):
    def opener(request, timeout=None):
        return FakeResp(page.encode("utf-8"))
    return opener


def main():
    # --- address_from_url: path / query / fragment / percent-encoded ---
    check(f.address_from_url("https://snowtrace.io/address/" + ADDR) == ADDR, "address in path")
    check(f.address_from_url("https://snowtrace.io/address/" + MIXED + "#code") == MIXED, "mixed case preserved, fragment boundary")
    check(f.address_from_url("https://snowtrace.io/address?contract=" + ADDR) == ADDR, "address in query value")
    check(f.address_from_url("https://snowtrace.io/x?q=prefix&contract=" + ADDR + "&page=1") == ADDR, "address in query middle")
    check(f.address_from_url("https://snowtrace.io/address/%30%78" + "a" * 40) == ADDR, "percent-encoded 0x prefix")
    check(f.address_from_url("https://snowtrace.io/address/" + ADDR + "/") == ADDR, "trailing slash boundary")
    check(f.address_from_url("") is None, "empty url -> None")
    check(f.address_from_url("https://snowtrace.io/address/notanaddress") is None, "no address -> None")
    check(f.address_from_url(None) is None, "None url -> None")
    # --- address_from_url: whole-run rejection (never truncate) ---
    check(f.address_from_url("https://snowtrace.io/address/0x" + "a" * 39) is None, "39 hex digits rejected")
    check(f.address_from_url("https://snowtrace.io/address/0x" + "a" * 41) is None, "41 hex digits rejected whole")
    check(f.address_from_url("https://snowtrace.io/address/0x" + "a" * 42) is None, "42 hex digits rejected whole")
    check(f.address_from_url("https://snowtrace.io/address/z" + ADDR) is None, "alphanumeric-glued left rejected")
    check(f.address_from_url("https://snowtrace.io/address/" + ADDR + "z") is None, "alphanumeric-glued right rejected")
    check(f.address_from_url("https://snowtrace.io/address/a" + ADDR) is None, "hex-glued left rejected")
    check(f.address_from_url("https://snowtrace.io/address/0x" + "g" * 40) is None, "non-hex after 0x rejected")
    check(f.address_from_url("https://snowtrace.io/a/" + ADDR + "/b/" + ADDR2) == ADDR, "first of two addresses returned")
    check(f.address_from_url("https://snowtrace.io/address/" + ADDR2) == ADDR2, "second fixture address")
    check(f.address_from_url("https://snowtrace.io/0x" + "a" * 41 + "/" + ADDR) == ADDR, "invalid 41-run skipped, later valid found")
    # --- helpers ---
    check(f.is_valid_address(ADDR) and not f.is_valid_address("0x123"), "is_valid_address")
    check(f.normalise_address(" " + ADDR + " ") == ADDR, "normalise trims")
    check(f.explorer_url_for_address(ADDR) == "https://snowtrace.io/address/" + ADDR, "explorer url builder")
    try:
        f.explorer_url_for_address("bad")
        check(False, "explorer builder rejects bad")
    except ValueError:
        check(True, "explorer builder rejects bad")
    check(f.validate_https_url("https://snowtrace.io/x") and not f.validate_https_url("http://x"), "https only")
    check(f.safe_relative_path("sub/Hook.sol") == "sub/Hook.sol", "safe subpath kept")
    check(f.safe_relative_path("../Hook.sol") is None, "dotdot rejected")
    check(f.safe_relative_path("Hook.txt") is None, "non-sol rejected")
    check(f.safe_relative_path("/abs/Hook.sol") is None, "absolute rejected")
    # --- extraction ---
    embedded = ('<html><head><title>Contract Hook</title></head><body>'
                '<script id="contract-source">' + json.dumps({"files": [
                    {"filename": "Hook.sol", "content": "// SPDX hook 1"},
                    {"filename": "lib/Util.sol", "content": "// util"}]}) + '</script></body></html>')
    files = f.extract_source_files(embedded)
    check(len(files) == 2 and files[0]["filename"] == "Hook.sol", "embedded JSON files extracted")
    check(f.extract_contract_name(embedded) == "Hook", "contract name from title")
    pre_page = ('<html><body><pre class="js-sourcecopyarea">contract A {}</pre>'
                '<pre class="js-sourcecopyarea" data-filename="B.sol">contract B {}</pre></body></html>')
    pre_files = f.extract_source_files(pre_page)
    check([x["filename"] for x in pre_files] == ["Contract.sol", "B.sol"], "pre blocks extracted with names")
    check(f.extract_source_files("") == [], "empty page -> no files")
    parsed = f.parse_explorer_page(embedded, "https://snowtrace.io/address/" + ADDR)
    check(parsed["address"] == ADDR and parsed["file_count"] == 2, "parse page carries address + count")
    # --- save + fake fetch ---
    with tempfile.TemporaryDirectory() as td:
        entries = f.save_files(files, "https://snowtrace.io/address/" + ADDR, td)
        check(len(entries) == 2 and (Path(td) / "Hook.sol").exists(), "save_files writes files")
        check((Path(td) / "Hook.sol.source.url.txt").read_text().strip().endswith(ADDR), "sidecar holds source url")
        check(len((Path(td) / "manifest.jsonl").read_text().strip().splitlines()) == 2, "manifest has 2 lines")
        result = f.fetch_and_save("https://snowtrace.io/address/" + ADDR, td + "/out", opener=fake_opener(embedded))
        check(result["contract_name"] == "Hook" and len(result["saved"]) == 2, "fetch_and_save with fake opener")
    try:
        f.fetch_text("http://insecure.example/x")
        check(False, "fetch_text rejects http")
    except ValueError:
        check(True, "fetch_text rejects http")
    # --- CLI codes ---
    check(f.main([]) == 2, "CLI exits 2 without url/address")
    check(f.main(["--url", "http://insecure.example/x"]) == 1, "CLI exits 1 on http URL")
    check(f.main(["--address", "bad"]) == 1, "CLI exits 1 on bad address")
    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
