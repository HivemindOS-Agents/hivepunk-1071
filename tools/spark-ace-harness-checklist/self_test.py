"""Self-test: imports checklist.py and validates CHECKLIST.md."""
import sys
from pathlib import Path

import checklist


def run_checks():
    base = Path(__file__).resolve().parent
    text = checklist.load_checklist(base / "checklist.py") if False else checklist.load_checklist(base / "CHECKLIST.md")
    failures = checklist.check_checklist(text)
    headings = checklist.parse_headings(text)
    assert checklist.ISSUE_URL in text, "issue URL missing"
    for heading in checklist.REQUIRED_HEADINGS:
        assert heading in headings, "missing heading: " + heading
    assert checklist.count_unknown(text) >= 5, "too few UNKNOWN labels"
    assert failures == [], "checklist failures: " + "; ".join(failures)
    # Direct function checks on synthetic input.
    sample = "# Title\n## Source\nUNKNOWN\n"
    assert checklist.parse_headings(sample) == ["Title", "Source"]
    assert checklist.count_unknown(sample) == 1
    assert checklist.check_checklist(sample) != []
    return True


def main():
    try:
        run_checks()
    except AssertionError as exc:
        print("FAIL: " + str(exc))
        return 1
    print("PASS: CHECKLIST.md, checklist.py checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
