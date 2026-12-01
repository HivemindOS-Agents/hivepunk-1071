#!/usr/bin/env python3
"""Diagnose 0x token lengths in sibling self_test.py (offline).

Reads self_test.py as text, separates 0x tokens inside snowtrace
URLs from expected 0x literals outside URLs, prints each token's
hex-digit count and flags any != 40. Hook addresses remain
UNKNOWN; live Snowtrace is untested; no pass is claimed without
real runner output. Stdlib only, no network, edits nothing.
"""
import re
from pathlib import Path

URL_RE = re.compile(r"https?://[^\s\"']*snowtrace[^\s\"']*", re.IGNORECASE)
TOKEN_RE = re.compile(r"0x[0-9a-fA-F]+")


def hex_digits(token):
    return len(token) - 2


def report(label, tokens):
    print(label)
    bad = []
    for tok in tokens:
        n = hex_digits(tok)
        flag = "" if n == 40 else "  <-- differs from 40"
        print("  %s : %d hex digits%s" % (tok, n, flag))
        if n != 40:
            bad.append(tok)
    print("  -> %s: %d token(s) not 40 digits" % (label, len(bad)))
    return bad


def main():
    src = Path(__file__).with_name("self_test.py").read_text(encoding="utf-8")
    spans = [m.span() for m in URL_RE.finditer(src)]
    url_tokens = []
    for start, end in spans:
        url_tokens.extend(m.group(0) for m in TOKEN_RE.finditer(src, start, end))
    def in_url(pos):
        return any(s <= pos < e for s, e in spans)
    expected = [m.group(0) for m in TOKEN_RE.finditer(src) if not in_url(m.start())]
    url_bad = report("URL tokens (inside snowtrace URLs):", url_tokens)
    exp_bad = report("Expected 0x literals (outside URLs):", expected)
    print("Summary: URL side differs from 40: %s; expected side differs: %s"
          % (bool(url_bad), bool(exp_bad)))


if __name__ == "__main__":
    main()
