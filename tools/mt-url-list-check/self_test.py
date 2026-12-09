"""Self-test for mt_url_list_check on temp fixtures. Standalone."""
import json
import tempfile
from pathlib import Path

import mt_url_list_check as m

CLEAN = "https://example.com/a\nhttps://example.org/b\n"


def main():
    p = m.profile_url_list_text(CLEAN)
    assert p == {"total_lines": 2, "blank_lines": 0, "comment_lines": 0,
                 "entry_count": 2, "valid_count": 2, "invalid_lines": [],
                 "missing_scheme_lines": [], "unsupported_scheme_lines": [],
                 "missing_host_lines": [], "hosts": ["example.com", "example.org"],
                 "duplicate_url_count": 0, "duplicate_host_count": 0,
                 "duplicate_urls": [], "duplicate_hosts": [],
                 "findings": [], "ok": True}, p
    # Blanks and comments (incl. indented) counted, not findings.
    p = m.profile_url_list_text("# heading\n\n  # note\nhttps://example.com/\n")
    assert p["total_lines"] == 4 and p["blank_lines"] == 1 and p["comment_lines"] == 2, p
    assert p["entry_count"] == 1 and p["findings"] == [] and p["ok"] is True, p
    # Empty and comment-only are findings.
    p = m.profile_url_list_text("")
    assert p["entry_count"] == 0 and p["findings"] == ["empty file"] and p["ok"] is False, p
    p = m.profile_url_list_text("# only\n\n")
    assert p["comment_lines"] == 1 and p["blank_lines"] == 1 and p["findings"] == ["empty file"], p
    # Missing scheme.
    p = m.profile_url_list_text("example.com/path\n")
    assert p["missing_scheme_lines"] == [1] and p["valid_count"] == 0, p
    assert p["findings"] == ["line 1: missing scheme"], p
    # Scheme-relative has host but no scheme.
    p = m.profile_url_list_text("//example.com/path\n")
    assert p["missing_scheme_lines"] == [1] and p["missing_host_lines"] == [], p
    assert p["findings"] == ["line 1: missing scheme"], p
    # Unsupported scheme, name lowercased in finding.
    p = m.profile_url_list_text("ftp://example.com/file\n")
    assert p["unsupported_scheme_lines"] == [1] and p["valid_count"] == 0, p
    assert p["findings"] == ["line 1: unsupported scheme: ftp"], p
    p = m.profile_url_list_text("FTP://example.com/file\n")
    assert p["findings"] == ["line 1: unsupported scheme: ftp"], p
    # Missing host.
    p = m.profile_url_list_text("http:///path\n")
    assert p["missing_host_lines"] == [1] and p["valid_count"] == 0, p
    assert p["findings"] == ["line 1: missing host"], p
    # Invalid: whitespace inside entry, bad IPv6, bad port.
    for bad in ("not a url\n", "http://[::1/path\n", "http://example.com:99999/\n"):
        p = m.profile_url_list_text(bad)
        assert p["invalid_lines"] == [1] and p["valid_count"] == 0 and p["ok"] is False, (bad, p)
        assert p["findings"] == ["line 1: invalid URL"], (bad, p)
    # Uppercase scheme/host are fine; host stored lowercased.
    p = m.profile_url_list_text("HTTPS://Example.COM/Path\n")
    assert p["valid_count"] == 1 and p["hosts"] == ["example.com"] and p["findings"] == [], p
    # Duplicate URLs: extra occurrences, including a repeat of a repeat.
    p = m.profile_url_list_text("https://example.com/a\nhttps://example.org/b\nhttps://example.com/a\nhttps://example.com/a\n")
    assert p["duplicate_url_count"] == 2 and p["duplicate_urls"] == ["https://example.com/a"], p
    assert p["duplicate_hosts"] == ["example.com"] and p["duplicate_host_count"] == 2, p
    assert p["findings"] == ["line 3: duplicate URL", "line 4: duplicate URL", "duplicate host: example.com (3 occurrences)"], p
    # Duplicate hosts without duplicate URLs.
    p = m.profile_url_list_text("https://example.com/a\nhttp://EXAMPLE.com/b\nhttps://other.net/\n")
    assert p["duplicate_url_count"] == 0 and p["duplicate_host_count"] == 1, p
    assert p["duplicate_hosts"] == ["example.com"] and p["hosts"] == ["example.com", "other.net"], p
    assert p["findings"] == ["duplicate host: example.com (2 occurrences)"], p
    # Mixed lines: per-line findings in order, line numbers absolute.
    p = m.profile_url_list_text("# c\nhttps://example.com/\nftp://x.net/\nno-scheme.net/p\nhttps:///p\n")
    assert p["valid_count"] == 1 and p["entry_count"] == 4, p
    assert p["findings"] == ["line 3: unsupported scheme: ftp", "line 4: missing scheme", "line 5: missing host"], p
    # BOM ignored; surrounding whitespace on an entry stripped.
    p = m.profile_url_list_text("\ufeff  https://example.com/  \n")
    assert p["valid_count"] == 1 and p["findings"] == [], p
    # '#' inside a URL is not a comment.
    p = m.profile_url_list_text("https://example.com/p#frag\n")
    assert p["comment_lines"] == 0 and p["valid_count"] == 1, p

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.txt"; good.write_text(CLEAN, encoding="utf-8")
        bad = root / "bad.txt"; bad.write_text("example.com/path\n", encoding="utf-8")
        dup = root / "dup.txt"; dup.write_text(CLEAN + CLEAN.splitlines()[0] + "\n", encoding="utf-8")
        disp, prof, errs = m.profile_path(str(good))
        assert (disp, errs) == (str(good), []) and prof["ok"] is True, prof
        assert m.profile_path(str(root / "nope.txt"))[2] == ["file not found"]
        assert m.main([str(good)]) == 0
        assert m.main([str(bad)]) == 1
        assert m.main([str(dup)]) == 1
        assert m.main([str(root / "nope.txt")]) == 1
        assert m.main([]) == 2
        assert m.main(["--format"]) == 2
        assert m.main(["--format", "yaml", str(good)]) == 2
        assert m.main(["--format=yaml", str(good)]) == 2
        assert m.main(["--bogus", str(good)]) == 2
        assert m.main(["--format", "json", str(good)]) == 0
        assert m.main(["--format=json", str(bad)]) == 1
        out = json.loads(json.dumps(m.profile_path(str(good))[1]))
        assert out["entry_count"] == 2 and out["hosts"] == ["example.com", "example.org"], out
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
