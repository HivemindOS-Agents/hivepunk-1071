"""Parser and validator for the SparkACEHarness checklist.

Offline, stdlib-only helpers used by self_test.py.
"""
import re
from pathlib import Path

ISSUE_URL = "https://github.com/XHToken/spark-ace-harness/issues/7"
ISSUE_TITLE = "HER Hack-Astron 10 Spark x SparkACEHarness"
REQUIRED_HEADINGS = [
    "Source",
    "Stated requirements",
    "Deliverables",
    "Later-build checklist",
    "Unknowns",
]


def load_checklist(path):
    return Path(path).read_text(encoding="utf-8")


def parse_headings(text):
    headings = []
    for line in text.splitlines():
        match = re.match(r"^#{1,3}\s+(.+?)\s*$", line)
        if match:
            headings.append(match.group(1).strip())
    return headings


def count_unknown(text):
    return len(re.findall(r"UNKNOWN", text))


def check_checklist(text):
    failures = []
    if ISSUE_URL not in text:
        failures.append("missing issue URL")
    if ISSUE_TITLE not in text:
        failures.append("missing issue title")
    headings = parse_headings(text)
    for required in REQUIRED_HEADINGS:
        if required not in headings:
            failures.append("missing heading: " + required)
    if count_unknown(text) < 5:
        failures.append("too few UNKNOWN labels")
    if "later-build" not in text.lower():
        failures.append("missing later-build framing")
    return failures


def main_check(path):
    return check_checklist(load_checklist(path))
