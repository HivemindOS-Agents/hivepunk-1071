#!/usr/bin/env python3
"""Offline self-test: no args, no network, inline fixtures only.

Checks explorer-page parsing (embedded JSON + <pre> shapes),
file saving with sidecar/manifest, address and path safety, the
injected-opener fetch path, and CLI exit codes. Exits 0 only when
every check passes. Prints ok:/FAIL: and Results: n/n.
"""
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import fetch_avalanche_hook_sources as f

CHECKS = 0
PASSED = 0
URL = "https://snowtrace.io/address/0x00000000000000000000000000000000000000a1"
JSON_PAGE = """<html><head><title>Contract AquaSpaceHook | Snowtrace</title></head>
<body><script type="application/json" id="contract-source">
{"contractName": "AquaSpaceHook", "compilerVersion": "v0.8.26+commit.8a372443",
 "files": [{"filename": "AquaSpaceHook.sol", "content": "// SPDX-License-Identifier: MIT\ncontract AquaSpaceHook {}"},
           {"filename": "libraries/Pool.sol", "content": "library Pool {}"}]}
</script></body></html>"""
PRE_PAGE = """<html><body><h1>WOOFiV2Hook</h1>
<pre class="js-sourcecopyarea" data-filename="WOOFiV2Hook.sol">contract WOOFiV2Hook {}</pre>
</body></html>"""


def check(cond, label):
    global CHECKS, PASSED
    CHECKS += 1
    if cond:
        PASSED += 1
        print("ok: %s" % label)
    else:
        print("FAIL: %s" % label)


class FakeResponse:
    def __init__(self, text):
        self._data = text.encode("utf-8")
    def read(self, n=-1):
        return self._data if n < 0 else self._data[:n]
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        return False


def main():
    # Address / URL helpers
    check(f.is_valid_address("0x" + "a" * 40), "valid address accepted")
    check(not f.is_valid_address("0x123"), "short address rejected")
    check(not f.is_valid_address("not-an-address"), "non-address rejected")
    check(f.address_from_url(URL) == "0x" + "0" * 39 + "a1", "address extracted from URL")
    check(f.address_from_url("https://example.com/page") is None, "no address in non-address URL")
    check(f.explorer_url_for_address("0x" + "b" * 40) ==
          "https://snowtrace.io/address/0x" + "b" * 40, "Snowtrace URL built from address")
    try:
        f.explorer_url_for_address("bad")
        check(False, "bad address raises")
    except ValueError:
        check(True, "bad address raises")
    check(f.validate_https_url("https://snowtrace.io/address/0x" + "c" * 40), "https URL accepted")
    check(not f.validate_https_url("http://snowtrace.io/x"), "http URL rejected")
    check(not f.validate_https_url("https://exa mple.com/x"), "URL with space rejected")

    # Filename safety
    check(f.safe_relative_path("Hook.sol") == "Hook.sol", "plain filename kept")
    check(f.safe_relative_path("lib/Pool.sol") == "lib/Pool.sol", "subdirectory kept")
    check(f.safe_relative_path("../evil.sol") is None, "parent traversal rejected")
    check(f.safe_relative_path("/abs/evil.sol") is None, "absolute path rejected")
    check(f.safe_relative_path("notes.txt") is None, "non-.sol rejected")
    check(f.safe_relative_path("") is None, "empty filename rejected")

    # Parsing: embedded JSON shape
    parsed = f.parse_explorer_page(JSON_PAGE, URL)
    check(parsed["contract_name"] == "AquaSpaceHook", "contract name from JSON page title")
    check(parsed["file_count"] == 2, "JSON page yields two files")
    check([x["filename"] for x in parsed["files"]] ==
          ["AquaSpaceHook.sol", "libraries/Pool.sol"], "JSON filenames in order")
    check("contract AquaSpaceHook" in parsed["files"][0]["content"], "JSON file content kept")
    check(parsed["address"] == "0x" + "0" * 39 + "a1", "parsed address matches URL")
    # Parsing: <pre> shape
    pre = f.parse_explorer_page(PRE_PAGE, URL)
    check(pre["contract_name"] == "WOOFiV2Hook", "contract name from h1")
    check(pre["file_count"] == 1 and pre["files"][0]["filename"] == "WOOFiV2Hook.sol",
          "pre page yields one named file")
    check(f.extract_source_files("") == [], "empty page yields no files")
    check(f.extract_source_files("<html>no source</html>") == [], "page without source yields no files")

    # Saving: files, sidecars, manifest
    with tempfile.TemporaryDirectory() as td:
        entries = f.save_files(parsed["files"], URL, td)
        check(len(entries) == 2, "two files saved")
        hook = Path(td) / "AquaSpaceHook.sol"
        pool = Path(td) / "libraries" / "Pool.sol"
        check(hook.exists() and pool.exists(), "saved files exist at safe paths")
        check("contract AquaSpaceHook" in hook.read_text(encoding="utf-8"), "saved content matches")
        check((Path(td) / "AquaSpaceHook.sol.source.url.txt").read_text(encoding="utf-8").strip() == URL,
              "sidecar holds explorer URL next to file")
        check((Path(td) / "libraries" / "Pool.sol.source.url.txt").exists(), "nested sidecar exists")
        lines = (Path(td) / "manifest.jsonl").read_text(encoding="utf-8").strip().splitlines()
        check(len(lines) == 2, "manifest has one line per file")
        first = json.loads(lines[0])
        check(first["file"] == "AquaSpaceHook.sol" and first["source_url"] == URL,
              "manifest maps file to explorer URL")
        try:
            f.save_files([{"filename": "../evil.sol", "content": "x"}], URL, td)
            check(False, "unsafe save raises")
        except ValueError:
            check(True, "unsafe save raises")
        try:
            f.save_files([], URL, td)
            check(False, "empty save raises")
        except ValueError:
            check(True, "empty save raises")

        # Fetch path with an injected opener (no network)
        text = f.fetch_text(URL, opener=lambda req, timeout=None: FakeResponse(JSON_PAGE))
        check("AquaSpaceHook" in text, "fetch_text returns page via injected opener")
        try:
            f.fetch_text("http://insecure.example/x")
            check(False, "fetch_text rejects http")
        except ValueError:
            check(True, "fetch_text rejects http")
        result = f.fetch_and_save(URL, str(Path(td) / "out"),
                                  opener=lambda req, timeout=None: FakeResponse(JSON_PAGE))
        check(len(result["saved"]) == 2, "fetch_and_save saves both files")

    # CLI exit codes (no network: use --help-level paths only)
    check(f.main([]) == 2, "CLI exits 2 without url/address")
    check(f.main(["--url", "http://insecure.example/x"]) == 1, "CLI exits 1 on http URL")
    check(f.main(["--address", "bad"]) == 1, "CLI exits 1 on bad address")

    print("\nResults: %d/%d checks passed" % (PASSED, CHECKS))
    return 0 if PASSED == CHECKS else 1


if __name__ == "__main__":
    sys.exit(main())
