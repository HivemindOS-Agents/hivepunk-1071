#!/usr/bin/env python3
"""Standalone cases for DUPLICATE_URL in oak_release_check.

Stdlib only, no network, writes nothing. Imports only
oak_release_check from this folder. Run alone here:

    python3 test_duplicate_url.py; echo exit=$?

Exits 0 only when every check passes, otherwise 1.
Status when written: UNRUN (no pass claimed).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import oak_release_check as orc

VERIF = "python3 self_test.py"
SELF = "1/1 passed"
CHECKS = []


def entry(name, url, oak_id):
    return "- %s | %s | %s | %s | %s" % (name, url, oak_id, VERIF, SELF)


def doc(*lines):
    return "\n".join(lines) + "\n"


def findings(text):
    return orc.check_text(text)["findings"]


def codes(text):
    return [f["code"] for f in findings(text)]


def dup_urls(text):
    return [f for f in findings(text) if f["code"] == "DUPLICATE_URL"]


def check(label, condition, detail=""):
    CHECKS.append((label, bool(condition), str(detail)))


# Case 1: exact duplicate URLs across two distinct entries.
t1 = doc(entry("alpha", "https://example.com/x", "oak-a"),
         entry("beta", "https://example.com/x", "oak-b"))
u1 = dup_urls(t1)
check("exact duplicate URLs give one DUPLICATE_URL finding", len(u1) == 1, u1)
check("exact duplicate finding names the normalised URL",
      u1 and "https://example.com/x" in u1[0]["detail"], u1)
check("exact duplicate finding counts 2 entries",
      u1 and "2 times" in u1[0]["detail"], u1)
check("distinct entries are not flagged as DUPLICATE_ENTRY",
      "DUPLICATE_ENTRY" not in codes(t1), codes(t1))
check("summary counts DUPLICATE_URL when present",
      orc.check_text(t1)["summary"]["by_code"].get("DUPLICATE_URL") == 1,
      orc.check_text(t1)["summary"]["by_code"])

# Case 2: case and trailing-slash duplicates normalise together.
t2 = doc(entry("alpha", "HTTPS://Example.com/X/", "oak-a"),
         entry("beta", "https://example.com/x", "oak-b"))
u2 = dup_urls(t2)
check("case and trailing-slash URLs give one DUPLICATE_URL finding",
      len(u2) == 1, u2)
check("case/trailing-slash finding names the normalised URL",
      u2 and "https://example.com/x" in u2[0]["detail"], u2)
check("case/trailing-slash finding counts 2 entries",
      u2 and "2 times" in u2[0]["detail"], u2)
check("case/trailing-slash pair is not a DUPLICATE_ENTRY",
      "DUPLICATE_ENTRY" not in codes(t2), codes(t2))

# Case 3: distinct URLs are not flagged.
t3 = doc(entry("alpha", "https://example.com/x", "oak-a"),
         entry("beta", "https://example.com/y", "oak-b"))
check("distinct URLs give no DUPLICATE_URL finding", dup_urls(t3) == [], dup_urls(t3))
check("distinct URLs leave DUPLICATE_URL out of the summary",
      "DUPLICATE_URL" not in orc.check_text(t3)["summary"]["by_code"],
      orc.check_text(t3)["summary"]["by_code"])

# Case 4: three entries sharing one URL give one finding.
t4 = doc(entry("alpha", "https://example.com/x", "oak-a"),
         entry("beta", "https://example.com/x", "oak-b"),
         entry("gamma", "https://example.com/x", "oak-c"))
u4 = dup_urls(t4)
check("three entries sharing one URL give one DUPLICATE_URL finding",
      len(u4) == 1, u4)
check("three-entry finding counts 3 entries",
      u4 and "3 times" in u4[0]["detail"], u4)
check("three-entry finding is not doubled by summary",
      orc.check_text(t4)["summary"]["by_code"].get("DUPLICATE_URL") == 1,
      orc.check_text(t4)["summary"]["by_code"])

# Case 5: the same entry duplicated gives DUPLICATE_ENTRY, not DUPLICATE_URL.
same = entry("alpha", "https://example.com/x", "oak-a")
t5 = doc(same, same)
check("same entry twice gives no DUPLICATE_URL finding", dup_urls(t5) == [], dup_urls(t5))
check("same entry twice still gives one DUPLICATE_ENTRY",
      codes(t5).count("DUPLICATE_ENTRY") == 1, codes(t5))
check("same entry twice does not add DUPLICATE_OAK_ID",
      "DUPLICATE_OAK_ID" not in codes(t5), codes(t5))

# Case 6: truncated entries and non-URL fields are not counted.
t6a = doc("- alpha | https://example.com/x",
          "- beta | https://example.com/x")
check("two truncated entries sharing a URL give no DUPLICATE_URL",
      dup_urls(t6a) == [], dup_urls(t6a))

t6b = doc("- alpha | https://example.com/x",
          entry("beta", "https://example.com/x", "oak-b"))
check("truncated entry plus complete entry sharing a URL give no DUPLICATE_URL",
      dup_urls(t6b) == [], dup_urls(t6b))

t6c = doc(entry("alpha", "not a url", "oak-a"),
          entry("beta", "not a url", "oak-b"))
check("non-URL fields give no DUPLICATE_URL", dup_urls(t6c) == [], dup_urls(t6c))
check("non-URL fields still report MISSING_URL",
      codes(t6c).count("MISSING_URL") == 2, codes(t6c))

# Report.
for label, ok, detail in CHECKS:
    if ok:
        print("ok: " + label)
    else:
        print("FAIL: " + label + " -- got " + detail)

passed = sum(1 for _, ok, _ in CHECKS if ok)
print("Results: %d/%d checks passed" % (passed, len(CHECKS)))
sys.exit(0 if passed == len(CHECKS) else 1)
